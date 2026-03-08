#!/usr/bin/env python3
"""
文档导入转换器：将 Word/PDF 文件转换为 Markdown 文本供 AI 读取
支持格式：.docx, .pdf
"""

import sys
import os
import pdfplumber
import pypandoc
from pathlib import Path

def convert_docx_to_md(input_file: str, output_file: str):
    """使用 pandoc 将 .docx 转换为 .md"""
    print(f"🔧 开始转换 DOCX 文件: {input_file} -> {output_file}")
    try:
        # 检查输入文件是否存在
        if not os.path.exists(input_file):
            print(f"❌ 输入文件不存在: {input_file}")
            return False
        
        # 获取文件大小
        file_size = os.path.getsize(input_file)
        print(f"📊 输入文件大小: {file_size} bytes")
        
        # 执行转换
        pypandoc.convert_file(input_file, 'markdown', outputfile=output_file)
        
        # 检查输出文件是否创建成功
        if os.path.exists(output_file):
            output_size = os.path.getsize(output_file)
            print(f"✅ DOCX 转换成功: {output_file}")
            print(f"📊 输出文件大小: {output_size} bytes")
            return True
        else:
            print(f"❌ 输出文件未创建: {output_file}")
            return False
            
    except ImportError as e:
        print(f"❌ Pandoc 库导入失败: {e}")
        print("💡 请安装 pandoc: https://pandoc.org/installing.html")
        print("💡 或安装 pypandoc: pip install pypandoc")
        return False
    except Exception as e:
        print(f"❌ DOCX 转换失败: {e}")
        import traceback
        print("🔍 详细错误栈:")
        traceback.print_exc()
        return False

def convert_pdf_to_md(input_file: str, output_file: str):
    """使用 pdfplumber 将 .pdf 转换为 .md"""
    try:
        text_content = []
        with pdfplumber.open(input_file) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    text_content.append(f"# 第 {page_num} 页\n\n{text}")
        
        full_text = "\n\n".join(text_content)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(full_text)
        return True
    except Exception as e:
        print(f"❌ 转换失败：{e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("用法：python ingest.py <文件名>")
        print("示例：python ingest.py contract.docx")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    # 检查文件是否存在
    if not os.path.exists(input_file):
        print(f"❌ 文件不存在：{input_file}")
        sys.exit(1)
    
    # 获取文件扩展名
    file_ext = Path(input_file).suffix.lower()
    
    # 确定输出文件名
    base_name = Path(input_file).stem
    output_file = f"{base_name}.md"
    
    # 检查输出文件是否已存在
    if os.path.exists(output_file):
        print(f"⚠️  文件已存在：{output_file}")
        response = input("是否覆盖？(y/n): ")
        if response.lower() != 'y':
            print("操作已取消")
            sys.exit(0)
    
    # 根据文件类型选择转换方法
    success = False
    if file_ext == '.docx':
        print(f"📄 正在转换 Word 文档：{input_file}")
        success = convert_docx_to_md(input_file, output_file)
    elif file_ext == '.pdf':
        print(f"📄 正在转换 PDF 文档：{input_file}")
        success = convert_pdf_to_md(input_file, output_file)
    else:
        print(f"❌ 不支持的文件格式：{file_ext}")
        print("仅支持 .docx 和 .pdf 格式")
        sys.exit(1)
    
    if success:
        print(f"✅ 转换完成：{output_file}")
        print(f"📝 您现在可以使用 '@{output_file} /review' 开始审查")
    else:
        print(f"❌ 转换失败：{input_file}")

if __name__ == "__main__":
    main()