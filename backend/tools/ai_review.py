#!/usr/bin/env python3
"""
AI 合同审查模块 (最终稳健版)
集成 Python 原生 Diff 引擎，支持结构化数据导出，修复逻辑断层
"""

import os
import json
import re
import difflib  # 核心比对库
import traceback
from typing import Dict, List, Any, Optional
from datetime import datetime

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️  OpenAI库未安装，请运行: pip install openai")

# ==========================================
# 🌟 核心比对引擎 (Python Native Diff)
# ==========================================
def generate_redline_markup(original_text: str, revised_text: str) -> str:
    """
    使用 Python difflib 生成精准的 Markdown 红蓝标记
    """
    original_text = str(original_text or "").replace('\n', '<br>')
    revised_text = str(revised_text or "").replace('\n', '<br>')
    
    matcher = difflib.SequenceMatcher(None, original_text, revised_text)
    result = []
    
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            result.append(original_text[i1:i2])
        elif tag == 'delete':
            content = original_text[i1:i2]
            if content.strip() or '<br>' in content: 
                result.append(f"~~[删除：{content}]~~")
            else:
                result.append(content)
        elif tag == 'insert':
            content = revised_text[j1:j2]
            if content.strip() or '<br>' in content:
                result.append(f"**[增加：{content}]**")
            else:
                result.append(content)
        elif tag == 'replace':
            del_text = original_text[i1:i2]
            ins_text = revised_text[j1:j2]
            if del_text.strip() or '<br>' in del_text:
                result.append(f"~~[删除：{del_text}]~~")
            else:
                result.append(del_text)
            if ins_text.strip() or '<br>' in ins_text:
                result.append(f"**[增加：{ins_text}]**")
            else:
                result.append(ins_text)
            
    return "".join(result)


# ==========================================
# 📂 基础工具函数
# ==========================================

def load_playbook(playbook_path: str = "references/playbook.md") -> str:
    try:
        if os.path.exists(playbook_path):
            with open(playbook_path, 'r', encoding='utf-8') as f:
                return f.read()
        return "默认谈判立场：未找到 Playbook 文件。"
    except Exception:
        return ""

def load_templates(templates_path: str = "references/templates.md") -> str:
    try:
        if os.path.exists(templates_path):
            with open(templates_path, 'r', encoding='utf-8') as f:
                return f.read()
        return ""
    except Exception:
        return ""

def load_review_skill(skill_path: str = "prompts/review-skill.md") -> str:
    """
    安全加载 review-skill.md，如果找不到文件，返回保底指令。
    """
    # 自动处理路径：尝试绝对路径，也尝试相对于当前文件的路径
    base_dir = os.path.dirname(os.path.dirname(__file__)) # 根据你的项目结构调整
    full_path = os.path.join(base_dir, skill_path)
    
    try:
        # 优先尝试拼接后的完整路径
        if os.path.exists(full_path):
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        # 其次尝试直接传进来的路径
        elif os.path.exists(skill_path):
            with open(skill_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        # 找不到文件的保底策略
        print(f"⚠️ 警告: 未找到 {skill_path}，使用默认 Prompt。")
        return """
        你现在是一名代表【{{SIDE}}】的资深律师。
        请审查合同，识别风险。
        请严格输出 JSON 格式，包含 modifications 数组。
        """
    except Exception as e:
        print(f"❌ 读取 Skill 文件失败: {e}")
        return "请严格输出 JSON 格式。"

def split_contract_by_clauses(contract_text: str, max_chunk_size: int = 6000) -> List[Dict[str, Any]]:
    if len(contract_text) <= max_chunk_size:
        return [{"text": contract_text, "is_full": True, "chunk_index": 0, "total_chunks": 1}]
    
    chunks = []
    for i in range(0, len(contract_text), max_chunk_size):
        chunk_text = contract_text[i:i + max_chunk_size]
        chunks.append({
            "text": chunk_text,
            "is_full": False,
            "chunk_index": len(chunks),
            "total_chunks": -1
        })
    for chunk in chunks:
        chunk["total_chunks"] = len(chunks)
    return chunks


# ==========================================
# 🧠 AI 分析核心函数 (分块版)
# ==========================================

def analyze_contract_chunk_with_ai(chunk_info: Dict[str, Any], filename: str, playbook_content: str, templates_content: str, api_key: str, base_url: Optional[str] = None, side: str = "甲方") -> Dict[str, Any]:
    """
    分块合同分析 - 已注入审阅立场参数
    """
    chunk_text = chunk_info["text"]
    chunk_index = chunk_info["chunk_index"]
    total_chunks = chunk_info["total_chunks"]
    
    # 1. 自动计算对手方
    opposite_side = "乙方" if "甲方" in side else "甲方"

    # 2. 读取 Skill 文件
    prompt_file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts", "review-skill.md")
    try:
        with open(prompt_file_path, 'r', encoding='utf-8') as f:
            raw_skill_content = f.read()
    except FileNotFoundError:
        raw_skill_content = f"你代表【{side}】。请严格输出 JSON 格式，包含 modifications 数组。"

    # 3. 动态渲染模板
    external_rules = raw_skill_content.replace("{{SIDE}}", side)\
                                      .replace("{{OPPOSITE_SIDE}}", opposite_side)\
                                      .replace("[CHUNK_INDEX]", str(chunk_index))\
                                      .replace("[TOTAL_CHUNKS]", str(total_chunks))

    # 4. 构建 System Prompt
    system_prompt = f"{external_rules}\n\n# 辅助知识库\n## 谈判手册:\n{playbook_content}\n## 标准模板:\n{templates_content}"

    # 5. 构建 User Prompt (不要漏了这行)
    user_prompt = f"请作为代表【{side}】的律师，审查以下合同分块（分块 {chunk_index + 1}/{total_chunks}）：\n\n{chunk_text[:12000]}"

    try:
        client = openai.OpenAI(api_key=api_key, base_url=base_url)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
            temperature=0.1,
            response_format={"type": "json_object"},
            max_tokens=8192
        )
        
        result_text = response.choices[0].message.content
        # 兼容性 JSON 解析
        try:
            result_json = json.loads(result_text, strict=False)
        except:
            cleaned = result_text.replace("```json", "").replace("```", "").strip()
            result_json = json.loads(cleaned, strict=False)

        modifications = result_json.get("modifications", [])
        structured_rows = []
        table_lines = [] 
        
        high_risk = 0
        attention = 0

        for mod in modifications:
            c_num = str(mod.get("clause_number", "未编号"))
            o_text = str(mod.get("original_text", ""))
            r_text = str(mod.get("revised_text", ""))
            reason = str(mod.get("reason", ""))
            risk = str(mod.get("risk_level", "")).upper()
            
            # 跳过无修改
            if o_text.strip() == r_text.strip(): continue

            # 生成红蓝对比
            redline_mk = generate_redline_markup(o_text, r_text)
            
            # 生成干净版
            import re
            clean_text = re.sub(r'~~\[删除：.*?\]~~', '', r_text)
            clean_text = clean_text.replace('**[增加：', '').replace(']**', '').replace('~~', '').replace('**', '').strip()

            if "RED" in risk: high_risk += 1
            elif "YELLOW" in risk: attention += 1
            
            # 存入结构化数据
            structured_rows.append({
                "clause_id": c_num,
                "original_text": o_text,
                "redline_markdown": redline_mk,
                "clean_revised_text": clean_text,
                "risk_level": risk,
                "reason": reason
            })

            # 🌟 修复点：确保这里生成的 Markdown 行也是 6 列，以便后续合并时对齐
            badge = "🔴 RED" if "RED" in risk else ("🟡 YELLOW" if "YELLOW" in risk else risk)
            
            # HTML 转义防止表格炸裂
            safe_o = o_text.replace("\n", "<br>").replace("|", "\|")
            safe_r = redline_mk.replace("\n", "<br>").replace("|", "\|")
            safe_c = clean_text.replace("\n", "<br>").replace("|", "\|")
            safe_reason = reason.replace("\n", "<br>").replace("|", "\|")

            # 输出 6 列：ID | 原文 | 红蓝 | 干净 | 理由 | 风险
            table_lines.append(f"| {c_num} | {safe_o} | {safe_r} | {safe_c} | {safe_reason} | {badge} |")

        return {
            "success": True,
            "content": "\n".join(table_lines),
            "structured_rows": structured_rows,
            "analysis": {
                "high_risk_count": high_risk,
                "attention_count": attention
            }
        }

    except Exception as e:
        print(f"❌ 分块 {chunk_index + 1} 代表{side}分析失败: {e}")
        return {"success": False, "error": str(e)}


# ==========================================
# 🧠 AI 分析核心函数 (单文档版 - 修复表格对齐)
# ==========================================
def analyze_contract_with_ai_single(contract_text: str, filename: str, playbook_content: str, templates_content: str, api_key: str, base_url: Optional[str] = None, side: str = "甲方") -> Dict[str, Any]:
    """
    单文档全篇分析 - 动态渲染 Prompt 模板版本
    """
    # 1. 确定对手方
    opposite_side = "乙方" if "甲方" in side else "甲方"

    # 2. 加载 Skill
    prompt_file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts", "review-skill.md")
    try:
        with open(prompt_file_path, 'r', encoding='utf-8') as f:
            raw_skill_content = f.read()
    except FileNotFoundError:
        raw_skill_content = f"你代表【{side}】。请严格输出 JSON 格式。"

    # 3. 动态渲染 (Inject Context)
    customized_skill = raw_skill_content.replace("{{SIDE}}", side)\
                                        .replace("{{OPPOSITE_SIDE}}", opposite_side)\
                                        .replace("[CHUNK_INDEX]", "1")\
                                        .replace("[TOTAL_CHUNKS]", "1")

    # 4. 构建 System Prompt
    system_prompt = f"""
{customized_skill}

---
# 📚 辅助知识库
## 📖 谈判手册 (Playbook)
{playbook_content}

## 📝 标准条款模板 (Standard Templates)
{templates_content}
"""

    # 5. User Prompt
    user_prompt = f"请作为代表【{side}】的资深律师，审查整份合同《{filename}》：\n\n{contract_text[:30000]}"

    try:
        client = openai.OpenAI(api_key=api_key, base_url=base_url)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"), 
            messages=[
                {"role": "system", "content": system_prompt}, 
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"},
            max_tokens=8192
        )

        result_text = response.choices[0].message.content
        try:
            result_json = json.loads(result_text, strict=False)
        except:
            cleaned = result_text.replace("```json", "").replace("```", "").strip()
            result_json = json.loads(cleaned, strict=False)

        modifications = result_json.get("modifications", [])
        structured_rows = []
        
        # 🌟 修复点：表头定义为 6 列
        table_lines = [
            "| 条款编号 | 原始条款 | AI 修订建议 (红蓝痕迹) | 修订后文本 (干净版本) | 修改理由 | 风险等级 |", 
            "| :--- | :--- | :--- | :--- | :--- | :--- |"
        ]
        
        current_date_str = datetime.now().strftime("%Y/%m/%d")
        high_risk = 0
        attention = 0

        for mod in modifications:
            c_num = str(mod.get("clause_number", "未编号"))
            o_text = str(mod.get("original_text", ""))
            r_text = str(mod.get("revised_text", ""))
            reason = str(mod.get("reason", ""))
            risk = str(mod.get("risk_level", "")).upper()
            
            if o_text.strip() == r_text.strip(): continue

            redline_mk = generate_redline_markup(o_text, r_text)
            
            import re
            clean_text = re.sub(r'~~\[删除：.*?\]~~', '', r_text)
            clean_text = clean_text.replace('**[增加：', '').replace(']**', '').replace('~~', '').replace('**', '').strip()

            if "RED" in risk: high_risk += 1
            elif "YELLOW" in risk: attention += 1

            structured_rows.append({
                "clause_id": c_num,
                "original_text": o_text,
                "redline_markdown": redline_mk,
                "clean_revised_text": clean_text,
                "risk_level": risk,
                "reason": reason
            })
            
            # 🌟 修复点：数据行也必须是 6 列，并正确转义
            badge = "🔴 RED" if "RED" in risk else ("🟡 YELLOW" if "YELLOW" in risk else risk)
            
            safe_o = o_text.replace("\n", "<br>").replace("|", "\|")
            safe_r = redline_mk.replace("\n", "<br>").replace("|", "\|")
            safe_c = clean_text.replace("\n", "<br>").replace("|", "\|")
            safe_reason = reason.replace("\n", "<br>").replace("|", "\|")
            
            # 正确拼接 6 列
            table_lines.append(f"| {c_num} | {safe_o} | {safe_r} | {safe_c} | {safe_reason} | {badge} |")

        final_content = f"# 修订对照表 (审阅立场: {side})\n\n**生成日期**: {current_date_str}\n\n" + "\n".join(table_lines)
        return {
            "success": True,
            "content": final_content,
            "structured_rows": structured_rows,
            "analysis": {
                "high_risk_count": high_risk,
                "attention_count": attention
            }
        }

    except Exception as e:
        print(f"❌ 代表{side}分析失败: {e}")
        return {"success": False, "error": str(e)}

# ==========================================
# 🧩 结果合并函数
# ==========================================

def merge_chunk_results(chunk_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not chunk_results: return {"success": False}
    
    total_high_risk = 0
    total_attention = 0
    merged_table_lines = ["| 条款编号 | 原始条款 | AI 修订建议 (红蓝痕迹) | 修订后文本 (干净版本) | 修改理由 | 风险等级 |", 
            "| :--- | :--- | :--- | :--- | :--- | :--- |"]
    all_structured_rows = []
    
    current_date = datetime.now().strftime("%Y/%m/%d")
    
    for result in chunk_results:
        if not result or not result.get("success"): continue
        
        analysis = result.get("analysis", {})
        total_high_risk += analysis.get("high_risk_count", 0)
        total_attention += analysis.get("attention_count", 0)
        
        if "structured_rows" in result:
            all_structured_rows.extend(result["structured_rows"])
            
        content = result.get("content", "")
        if not content: continue
        lines = content.strip().split('\n')
        
        # 跳过合并分块中的表头
        data_started = False
        for line in lines:
            if line.strip().startswith('|') and '---' in line:
                data_started = True
                continue
            if data_started and line.strip().startswith('|'):
                merged_table_lines.append(line)

    final_content = f"# 修订对照表\n\n**生成日期**: {current_date}\n\n" + "\n".join(merged_table_lines)
    
    return {
        "success": True,
        "analysis": {
            "high_risk_count": total_high_risk,
            "attention_count": total_attention
        },
        "content": final_content,
        "structured_rows": all_structured_rows
    }


# ==========================================
# 🚀 主入口函数
# ==========================================

def analyze_contract_with_ai(contract_text: str, filename: str = "contract.md", side: str = "甲方") -> Dict[str, Any]:
    playbook = load_playbook()
    templates = load_templates()
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    
    if not api_key:
        return {"success": False, "message": "API Key缺失"}

    chunks = split_contract_by_clauses(contract_text)
    
    if len(chunks) == 1 and chunks[0].get("is_full", False):
        # 🌟 传入 side
        return analyze_contract_with_ai_single(contract_text, filename, playbook, templates, api_key, base_url, side=side)
    else:
        results = []
        for chunk in chunks:
            # 🌟 传入 side
            res = analyze_contract_chunk_with_ai(chunk, filename, playbook, templates, api_key, base_url, side=side)
            if res: results.append(res)
        return merge_chunk_results(results)

# 兼容性函数
def generate_review_report(analysis_result: Dict[str, Any], filename: str) -> str:
    analysis = analysis_result.get("analysis", {})
    high = analysis.get("high_risk_count", 0)
    att = analysis.get("attention_count", 0)
    return f"# 审查报告: {filename}\n风险项: 高({high}) 注意({att})"

def generate_redline_table(analysis_result: Dict[str, Any]) -> str:
    return analysis_result.get("content", "")