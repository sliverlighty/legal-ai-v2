import sys
import difflib
import os

def generate_redline_markup(original_text: str, revised_text: str) -> str:
    """核心比对引擎：完全模拟后端处理 AI 结果的动作"""
    matcher = difflib.SequenceMatcher(None, original_text, revised_text)
    result = []
    
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            result.append(original_text[i1:i2])
        elif tag == 'delete':
            result.append(f"~~[删除：{original_text[i1:i2]}]~~")
        elif tag == 'insert':
            result.append(f"**[增加：{revised_text[j1:j2]}]**")
        elif tag == 'replace':
            result.append(f"~~[删除：{original_text[i1:i2]}]~~**[增加：{revised_text[j1:j2]}]**")
            
    return "".join(result)

def main():
    # 检查是否在运行时"发送"了两个文件
    if len(sys.argv) != 3:
        print("❌ 错误：发送的参数数量不对！")
        print("👉 正确用法: python diff_tool.py <原始文本文件> <修改后文本文件>")
        sys.exit(1)

    # 接收你"发送"过来的两个文件路径
    orig_file = sys.argv[1]
    rev_file = sys.argv[2]
    out_file = "final_simulated_result.md"

    # 验证文件是否存在
    if not os.path.exists(orig_file):
        print(f"❌ 找不到文件：{orig_file}")
        sys.exit(1)
    if not os.path.exists(rev_file):
        print(f"❌ 找不到文件：{rev_file}")
        sys.exit(1)

    # 模拟后端读取 AI 生成的内容
    with open(orig_file, 'r', encoding='utf-8') as f:
        origin_text = f.read()
    with open(rev_file, 'r', encoding='utf-8') as f:
        revised_text = f.read()

    # 核心动作：把两段文本扔进比对引擎
    print(f"🤖 正在比对 {orig_file} 和 {rev_file} ...")
    final_markup = generate_redline_markup(origin_text, revised_text)

    # 模拟送往 Excel 工厂前的最后一步：输出为 Markdown
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(final_markup)

    print(f"✅ 模拟完成！带红蓝标记的最终文本已生成：{out_file}")

if __name__ == "__main__":
    main()