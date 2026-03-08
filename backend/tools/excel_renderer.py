import xlsxwriter
import io
import re

def generate_complex_excel(structured_data: list) -> io.BytesIO:
    """
    将结构化数据转换为 Excel
    路径: backend/tools/excel_renderer.py
    功能: 
      1. 红蓝配色富文本渲染 (类似 text_comparation)
      2. 包含 Clean 版本列 (无富文本)
      3. 严格执行指定列宽
    """
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet("审查结果")

    # ================= 1. 样式定义 =================
    # 表头样式
    header_fmt = workbook.add_format({
        'bold': True, 'bg_color': '#D9D9D9', 'border': 1, 'align': 'center', 'valign': 'vcenter', 'font_size': 11
    })
    # 基础单元格样式 (自动换行 + 顶部对齐)
    base_fmt = workbook.add_format({
        'text_wrap': True, 'valign': 'top', 'border': 1, 'font_size': 10
    })
    
    # 红蓝富文本样式
    rich_delete_fmt = workbook.add_format({'font_color': 'red', 'font_strikeout': True})  # 红色删除线
    rich_add_fmt = workbook.add_format({'font_color': 'blue', 'bold': True})             # 蓝色加粗
    rich_normal_fmt = workbook.add_format({'font_color': 'black'})                       # 普通黑色

    # 风险等级样式 (可选，用于高亮风险列)
    risk_red_fmt = workbook.add_format({'text_wrap': True, 'valign': 'top', 'border': 1, 'font_color': 'red', 'bold': True})
    risk_yellow_fmt = workbook.add_format({'text_wrap': True, 'valign': 'top', 'border': 1, 'font_color': '#FFC000', 'bold': True})

    # ================= 2. 列定义与宽度设置 =================
    # 根据你的要求：
    # 1: 15 (编号)
    # 2: 30 (原文)
    # 3: 50 (修改内容 - 红蓝痕迹)
    # 4: 40 (Clean版 - 新增)
    # 5: 40 (修改理由)
    
    headers = ["条款编号", "原始条款", "AI 修订建议 (红蓝痕迹)", "修订后文本 (Clean)", "修改理由", "风险等级"]
    
    worksheet.set_column('A:A', 15)  # 1. 条款编号
    worksheet.set_column('B:B', 30)  # 2. 原文
    worksheet.set_column('C:C', 50)  # 3. 修改内容 (红蓝)
    worksheet.set_column('D:D', 40)  # 4. Clean版 (新增)
    worksheet.set_column('E:E', 40)  # 5. 修改理由
    worksheet.set_column('F:F', 15)  # 6. 风险等级 (额外附带)

    # 写入表头
    for col, h in enumerate(headers):
        worksheet.write(0, col, h, header_fmt)

    # ================= 3. 数据写入 =================
    for row_idx, item in enumerate(structured_data, start=1):
        # --- A列: 条款编号 ---
        worksheet.write(row_idx, 0, item.get('clause_id', ''), base_fmt)
        
        # --- B列: 原始条款 ---
        original = item.get('original_text', '').replace('<br>', '\n')
        worksheet.write(row_idx, 1, original, base_fmt)

        # --- C列: 红蓝痕迹 (核心逻辑) ---
        # 这一步对应之前的 text_comparation.py 逻辑
        redline_text = item.get('redline_markdown', '').replace('<br>', '\n')
        
        # 正则切分: 匹配 ~~[删除:x]~~ 或 **[增加:x]**
        parts = re.split(r'(~~\[删除：.*?\]~~|\*\*\[增加：.*?\]\*\*)', redline_text)
        
        rich_segments = []
        for part in parts:
            if not part: continue
            
            if part.startswith('~~') and part.endswith('~~'):
                # 提取内容，去除标记
                content = part[2:-2].replace('[删除：', '').replace(']', '')
                rich_segments.append(rich_delete_fmt)
                rich_segments.append(content)
            elif part.startswith('**') and part.endswith('**'):
                # 提取内容，去除标记
                content = part[2:-2].replace('[增加：', '').replace(']', '')
                rich_segments.append(rich_add_fmt)
                rich_segments.append(content)
            else:
                # 普通文本
                rich_segments.append(rich_normal_fmt)
                rich_segments.append(part)
        
        # 必须追加单元格基础格式
        rich_segments.append(base_fmt)
        
        try:
            if len(rich_segments) > 1:
                worksheet.write_rich_string(row_idx, 2, *rich_segments)
            else:
                worksheet.write(row_idx, 2, redline_text, base_fmt)
        except:
            worksheet.write(row_idx, 2, redline_text, base_fmt)

        # --- D列: 干净版本 (完全符合要求) ---
        clean_text = item.get('clean_revised_text', '').replace('<br>', '\n')
        worksheet.write(row_idx, 3, clean_text, base_fmt)

        # --- E列: 修改理由 ---
        reason = item.get('reason', '').replace('<br>', '\n')
        worksheet.write(row_idx, 4, reason, base_fmt)

        # --- F列: 风险等级 ---
        risk = item.get('risk_level', '')
        r_fmt = risk_red_fmt if 'RED' in risk else (risk_yellow_fmt if 'YELLOW' in risk else base_fmt)
        worksheet.write(row_idx, 5, risk, r_fmt)

    workbook.close()
    output.seek(0)
    return output