#!/usr/bin/env python3
"""
文档导出转换器 - 高级版 (红蓝配色)
将 Markdown 修订对照表转换为 Excel 表格，实现红蓝配色富文本渲染
支持：新增内容蓝色加粗，删除内容红色删除线，自动换行
"""

import sys
import os
import re
from pathlib import Path

# Excel 转换依赖
from openpyxl import Workbook
from openpyxl.styles import Alignment
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont

# Word 转换依赖 (保留原有功能)
import pypandoc

def parse_markdown_cell_advanced(cell_text: str) -> CellRichText:
    """
    高级 Markdown 单元格解析器 - 支持红蓝配色渲染
    新增内容：蓝色加粗 **[增加：新增文字]**
    删除内容：红色删除线 ~~[删除：原有文字]~~
    普通文本：黑色
    """
    if not cell_text:
        return CellRichText([TextBlock(InlineFont(), "")])
    
    # 第一步：预处理换行，将 <br> 替换为 Excel 换行符 \n
    cell_text = cell_text.replace('<br>', '\n')
    
    # 第二步：使用正则表达式切分文本片段
    # 匹配 **...** 或 ~~...~~ 模式
    pattern = r'(\*\*.*?\*\*|~~.*?~~)'
    
    # 使用正则表达式分割文本
    parts = re.split(pattern, cell_text)
    
    text_blocks = []
    
    for part in parts:
        if not part:
            continue
            
        # 处理新增内容：**[增加：新增文字]**
        if part.startswith('**') and part.endswith('**'):
            # 移除 ** 标记
            text_content = part[2:-2]
            # 蓝色加粗样式
            text_blocks.append(TextBlock(
                InlineFont(color='0000FF', b=True),  # 蓝色 + 加粗
                text_content
            ))
            
        # 处理删除内容：~~[删除：原有文字]~~
        elif part.startswith('~~') and part.endswith('~~'):
            # 移除 ~~ 标记
            text_content = part[2:-2]
            # 红色删除线样式
            text_blocks.append(TextBlock(
                InlineFont(color='FF0000', strike=True),  # 红色 + 删除线
                text_content
            ))
            
        # 普通文本
        else:
            # 黑色默认样式
            text_blocks.append(TextBlock(
                InlineFont(color='000000'),  # 黑色
                part
            ))
    
    return CellRichText(text_blocks)

def parse_markdown_table_advanced(content: str):
    """
    高级 Markdown 表格解析器 - 支持四列表格结构
    如果内容不是标准表格，强制构建表格行
    """
    # 确保使用模块级别的 re 模块
    global re
    
    lines = content.strip().split('\n')
    table_lines = []
    
    # 第一步：尝试解析标准 Markdown 表格
    for line in lines:
        line = line.strip()
        
        # 跳过空行和表头分隔行 (|---| 格式)
        if not line or line.startswith('|---') or re.match(r'^\|[-:\s]+\|$', line):
            continue
        
        # 只处理包含管道符的数据行
        if '|' not in line:
            continue
        
        # 确保行以 | 开始和结束（标准的 Markdown 表格格式）
        if not line.startswith('|'):
            line = '|' + line
        if not line.endswith('|'):
            line = line + '|'
        
        # 移除行首尾的管道符
        line = line[1:-1]
        
        # 分割单元格（考虑单元格内可能包含 | 字符的情况）
        # 使用简单分割，因为单元格内不应该包含未转义的 | 字符
        cells = [cell.strip() for cell in line.split('|')]
        table_lines.append(cells)
    
    # 第二步：如果检测到标准表格，直接返回
    if table_lines:
        headers = table_lines[0] if len(table_lines) > 0 else []
        data_rows = table_lines[1:] if len(table_lines) > 1 else []
        return headers, data_rows
    
    # 第三步：未检测到标准表格，强制构建表格
    print("🔧 未检测到标准Markdown表格，尝试强制构建...")
    
    # 常见表头关键词
    header_keywords = ['条款', '条款编号', '原文', '修改内容', '修改建议', '修改理由', '风险', '风险等级', '建议', '审查结果']
    data_keywords = ['第', '条款', 'clause', '修改', '风险', '建议', '理由', '分析']
    
    # 尝试识别潜在的表格结构
    potential_headers = []
    potential_rows = []
    
    # 尝试从内容中提取结构化的审查结果
    sections = content.split('\n\n')
    
    for section in sections:
        section = section.strip()
        if not section:
            continue
        
        # 检查是否是标题行
        if any(keyword in section for keyword in header_keywords) and len(section) < 100:
            # 可能是表头，尝试分割
            header_candidates = re.split(r'[：:|\t]', section)
            if len(header_candidates) >= 2:
                potential_headers = [h.strip() for h in header_candidates if h.strip()]
                print(f"🔧 检测到潜在表头: {potential_headers}")
        
        # 检查是否是数据行
        elif any(keyword in section for keyword in data_keywords):
            # 尝试提取条款信息
            lines_in_section = section.split('\n')
            for line_text in lines_in_section:
                line_text = line_text.strip()
                if not line_text:
                    continue
                
                # 尝试分割成多个部分
                # 方法1：按中文标点分割
                parts = re.split(r'[。；;]', line_text)
                
                # 方法2：按数字编号分割（如 1.、2.、等）
                if len(parts) < 2:
                    parts = re.split(r'\d+[\.、]', line_text)
                
                # 方法3：按关键词分割
                if len(parts) < 2:
                    keywords = ['条款', '原文', '修改', '建议', '风险', '理由']
                    for kw in keywords:
                        if kw in line_text:
                            idx = line_text.find(kw)
                            if idx > 0:
                                parts = [line_text[:idx], line_text[idx:]]
                                break
                
                # 清理分割结果
                cleaned_parts = [p.strip() for p in parts if p.strip()]
                
                # 如果找到2-4个有意义的片段，认为是表格行
                if 2 <= len(cleaned_parts) <= 4:
                    potential_rows.append(cleaned_parts)
                    print(f"🔧 构建表格行: {cleaned_parts}")
    
    # 第四步：如果没有识别到结构化数据，构建默认表格
    if not potential_rows:
        print("🔧 未识别到结构化数据，构建默认表格...")
        
        # 默认表头
        default_headers = ['条款编号', '原文', '修改内容', '修改理由']
        potential_headers = default_headers
        
        # 尝试从内容中提取条款信息
        
        # 提取所有可能的条款段落
        clauses = re.findall(r'[（\(]?\d+[\.）\)]?\s*[：:]\s*.*?(?=\n\n|\n\s*\d+[\.）\)]|\Z)', content, re.DOTALL)
        
        if not clauses:
            # 如果没有数字编号，尝试按句号分割
            clauses = re.split(r'[。！？]', content)
            clauses = [c.strip() for c in clauses if len(c.strip()) > 20]
        
        # 为每个条款构建表格行
        for i, clause_text in enumerate(clauses[:10]):  # 最多10个条款
            if not clause_text:
                continue
            
            # 生成行数据
                row = [
                    f"{i+1}.0",  # 条款编号
                    clause_text[:50] + ("..." if len(clause_text) > 50 else ""),  # 原文摘要
                    "**[建议修改]**",  # 修改内容（使用标准星号格式，避免大括号）
                    "基于公司谈判手册的标准化条款"  # 修改理由
                ]
            potential_rows.append(row)
    
    # 第五步：确保表头和数据行匹配
    if not potential_headers:
        # 根据数据行的列数生成表头
        if potential_rows:
            col_count = len(potential_rows[0]) if potential_rows else 4
            default_headers_map = {
                2: ['条款', '内容'],
                3: ['条款编号', '原文', '修改建议'],
                4: ['条款编号', '原文', '修改内容', '修改理由'],
                5: ['条款编号', '条款主题', '原文', '修改内容', '修改理由']
            }
            potential_headers = default_headers_map.get(col_count, default_headers_map[4])
    
    # 确保所有数据行有相同的列数（以表头为准）
    if potential_headers and potential_rows:
        target_cols = len(potential_headers)
        normalized_rows = []
        
        for row in potential_rows:
            if len(row) < target_cols:
                # 补充缺失的列
                row = row + [""] * (target_cols - len(row))
            elif len(row) > target_cols:
                # 截断多余的列
                row = row[:target_cols]
            normalized_rows.append(row)
        
        potential_rows = normalized_rows
    
    return potential_headers, potential_rows

def export_to_excel_advanced(input_file: str, output_file: str) -> bool:
    """
    高级 Excel 导出 - 支持红蓝配色富文本渲染
    即使不是标准表格格式，也会强制构建Excel文件
    """
    try:
        print(f"📊 正在转换 Excel 表格（红蓝配色）：{input_file}")
        
        # 读取 Markdown 文件内容
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"📊 原始内容长度: {len(content)} 字符")
        print(f"🔍 前200字符: {content[:200] if len(content) > 200 else content}")
        
        # 解析表格（使用高级解析器）
        headers, data_rows = parse_markdown_table_advanced(content)
        
        print(f"🔧 解析结果 - 表头数: {len(headers)}, 数据行数: {len(data_rows)}")
        print(f"🔧 表头: {headers}")
        
        # 如果解析后仍然没有表头，构建最小默认表格
        if not headers:
            print(f"🔧 解析后无表头，构建最小默认表格")
            headers = ['条款编号', '原文', '修改内容', '修改理由']
        
        # 如果没有数据行，构建一个示例行
        if not data_rows:
            print(f"🔧 解析后无数据行，构建示例数据")
            data_rows = [
                ["1.0", "未识别到具体的合同条款", "**[建议: 请提供具体合同文本进行详细审查]**", "AI未能识别结构化条款信息"]
            ]
        
        print(f"✅ 最终表头: {headers}")
        print(f"✅ 最终数据行数: {len(data_rows)}")
        
        # 创建 Excel 工作簿
        wb = Workbook()
        ws = wb.active
        
        # 根据表头动态设置工作表名称
        if len(headers) >= 3 and '修改' in headers[2]:
            ws.title = "合同修订对照表"
        else:
            ws.title = "AI审查结果"
        
        # 智能列宽设置
        column_widths = {
            1: 15,  # 条款编号列
            2: 30,  # 原文列
            3: 50,  # 修改内容列（根据要求设为50）
            4: 40,  # 修改理由列（根据要求设为40）
        }
        
        # 写入表头（使用高级富文本渲染）
        for col_idx, header_text in enumerate(headers, start=1):
            # 处理表头中的日期标记（如 [2026/02/18]）
            rich_text = parse_markdown_cell_advanced(header_text)
            cell = ws.cell(row=1, column=col_idx, value=rich_text)
            
            # 设置单元格样式：自动换行 + 顶部对齐
            cell.alignment = Alignment(
                wrap_text=True,
                vertical='top',
                horizontal='left'
            )
            
            # 设置表头单元格为加粗
            from openpyxl.styles import Font
            cell.font = Font(bold=True)
            
            # 设置列宽
            col_letter = ws.cell(row=1, column=col_idx).column_letter
            if col_idx in column_widths:
                ws.column_dimensions[col_letter].width = column_widths[col_idx]
            else:
                # 默认列宽
                ws.column_dimensions[col_letter].width = 20
        
        # 写入数据行（使用高级富文本渲染）
        for row_idx, row_data in enumerate(data_rows, start=2):
            for col_idx, cell_text in enumerate(row_data, start=1):
                rich_text = parse_markdown_cell_advanced(cell_text)
                cell = ws.cell(row=row_idx, column=col_idx, value=rich_text)
                
                # 设置单元格样式：自动换行 + 顶部对齐
                cell.alignment = Alignment(
                    wrap_text=True,
                    vertical='top',
                    horizontal='left'
                )
        
        # 保存 Excel 文件
        wb.save(output_file)
        
        print(f"✅ Excel 转换完成：{output_file}")
        print(f"   - 表头数: {len(headers)}")
        print(f"   - 数据行数: {len(data_rows)}")
        print(f"   - 已应用红蓝配色：新增内容蓝色加粗，删除内容红色删除线")
        print(f"   - 已设置智能列宽：修改内容(50)，修改理由(40)")
        print(f"   - 单元格已启用自动换行和顶部对齐")
        return True
        
    except Exception as e:
        print(f"❌ Excel 转换失败：{e}")
        import traceback
        traceback.print_exc()
        return False

# 保留原有的 Word 导出函数（兼容性）
def export_to_word(input_file: str, output_file: str) -> bool:
    """
    将 Markdown 转换为 Word 文档 (DOCX)
    使用 GitHub Flavored Markdown (gfm) 格式实现 WYSIWYG
    """
    try:
        print(f"📝 正在转换 Word 文档：{input_file}")
        
        # 使用 'gfm' 格式（GitHub Flavored Markdown）以正确渲染 Markdown 语法
        pypandoc.convert_file(
            input_file,
            'docx',
            outputfile=output_file,
            format='gfm'  # 关键参数：启用 Markdown 语法渲染
        )
        
        print(f"✅ Word 转换完成：{output_file}")
        print(f"   - 已渲染 **加粗**、~~删除线~~ 和 <br> 等 Markdown 语法")
        return True
        
    except Exception as e:
        print(f"❌ Word 转换失败：{e}")
        return False

# 原有的表格判断函数（保持兼容性）
def is_markdown_table(content: str) -> bool:
    """
    判断内容是否为 Markdown 表格格式
    """
    lines = content.strip().split('\n')
    if len(lines) < 2:
        return False
    
    # 检查前几行是否包含表格特征
    table_line_count = 0
    for i, line in enumerate(lines[:5]):  # 检查前5行
        line = line.strip()
        if line and '|' in line:
            # 检查是否为表头分隔线或数据行
            if re.match(r'^\|[-:\s]+\|$', line) or re.match(r'^\|.*\|.*\|$', line):
                table_line_count += 1
    
    return table_line_count >= 2

def determine_output_format(input_file: str) -> str:
    """
    根据文件名和内容判断输出格式
    """
    filename = Path(input_file).stem.lower()
    
    # 文件名判断
    if 'redline' in filename or 'table' in filename:
        return 'excel'
    
    # 内容判断
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read(5000)  # 读取前5000个字符判断
        
        if is_markdown_table(content):
            return 'excel'
    except Exception:
        pass
    
    return 'word'

def main():
    # 命令行参数检查
    if len(sys.argv) < 2:
        print("📘 用法：python export.py <文件名>")
        print("📘 示例：python export.py review_report.md")
        print("\n📋 功能说明：")
        print("  - 自动检测文件类型：表格 → Excel，文档 → Word")
        print("  - 支持高级红蓝配色渲染：新增内容蓝色加粗，删除内容红色删除线")
        print("  - 智能列宽设置：修改内容(50)，修改理由(40)")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    # 检查文件是否存在
    if not os.path.exists(input_file):
        print(f"❌ 文件不存在：{input_file}")
        sys.exit(1)
    
    # 获取文件扩展名（必须是 .md）
    if not input_file.lower().endswith('.md'):
        print(f"⚠️  文件不是 .md 格式：{input_file}")
        response = input("是否继续？(y/n): ")
        if response.lower() != 'y':
            print("操作已取消")
            sys.exit(0)
    
    # 确定输出格式
    output_format = determine_output_format(input_file)
    
    # 确定输出文件名
    base_name = Path(input_file).stem
    if output_format == 'excel':
        output_file = f"{base_name}.xlsx"
    else:
        output_file = f"{base_name}.docx"
    
    # 检查输出文件是否已存在
    if os.path.exists(output_file):
        print(f"⚠️  文件已存在：{output_file}")
        response = input("是否覆盖？(y/n): ")
        if response.lower() != 'y':
            print("操作已取消")
            sys.exit(0)
    
    # 执行转换
    success = False
    if output_format == 'excel':
        success = export_to_excel_advanced(input_file, output_file)
    else:
        success = export_to_word(input_file, output_file)
    
    # 结果反馈
    if success:
        print(f"\n🎉 导出成功！")
        print(f"📂 输出文件：{output_file}")
        print(f"💡 提示：请用 Excel 打开文件查看红蓝配色效果")
        print(f"      新增内容显示为蓝色加粗，删除内容显示为红色删除线")
    else:
        print(f"\n❌ 导出失败：{input_file}")
        sys.exit(1)

if __name__ == "__main__":
    main()