#!/usr/bin/env python3
"""
AI 法律顾问 - FastAPI 后端
提供文件转换和Excel导出API接口
"""

# ===== 强制加载环境变量（解决VS Code终端环境注入问题） =====
import os
import sys
from pathlib import Path

# ==========================================
# 🌟 核心：确保项目路径被 Python 识别
# ==========================================
# 获取 backend 目录的绝对路径
BASE_DIR = Path(__file__).parent.absolute()
# 将 backend 目录及其 tools 目录加入搜索路径
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
if str(BASE_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(BASE_DIR / "tools"))

# ==========================================
# 🔐 环境变量加载 (保持你原有的逻辑)
# ==========================================
try:
    from dotenv import load_dotenv
    # 强制加载项目根目录的 .env 文件
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    load_dotenv(dotenv_path=env_path, override=True)
    
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        key_preview = api_key[:5] + "..." + api_key[-4:] if len(api_key) > 9 else "***"
        print(f"🔧 DEBUG: API Key loaded: {key_preview}")
        if "您的OpenAI_API_KEY_请替换为真实密钥" in api_key:
            print("⚠️  DEBUG: 检测到占位符API Key - 请替换为真实密钥")
    else:
        print("🔧 DEBUG: API Key not loaded")
    print(f"✅ DEBUG: 环境变量强制加载完成 from {env_path}")
except ImportError:
    print("❌ DEBUG: python-dotenv 未安装，环境变量加载失败")
except Exception as e:
    print(f"❌ DEBUG: 环境变量加载异常: {e}")

# ==========================================
# 📦 标准库与框架导入
# ==========================================
import tempfile
import uvicorn
import json
from fastapi import FastAPI, UploadFile, File, HTTPException, Request, Form
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

# 🌟 从新位置导入你的工具 (不再需要 ai_review. 前缀)
from tools.ai_review import analyze_contract_with_ai, generate_review_report, generate_redline_table
from tools.excel_renderer import generate_complex_excel

# ===== 二次环境变量加载（向后兼容） =====
try:
    from dotenv import load_dotenv
    # 从项目根目录加载 .env 文件
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
    print(f"✅ 已加载环境变量文件: {env_path}")
except ImportError:
    print("⚠️  python-dotenv 未安装，跳过环境变量加载")
except Exception as e:
    print(f"⚠️  加载环境变量失败: {e}")

# 添加当前目录到路径，以便导入本地工具
sys.path.append(str(Path(__file__).parent))

# 检查环境变量 - API Key 配置
def check_environment():
    """检查关键环境变量配置"""
    print("🔍 环境变量检查:")
    
    # 检查 OPENAI_API_KEY
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        key_preview = openai_key[:5] + "..." + openai_key[-4:] if len(openai_key) > 9 else "***"
        print(f"   ✅ OPENAI_API_KEY: {key_preview}")
        
        # 检查是否是默认占位符
        if "您的OpenAI_API_KEY_请替换为真实密钥" in openai_key:
            print("   ⚠️  警告: 使用的是占位符密钥，请替换为真实 API 密钥")
            print("   💡 请编辑 .env 文件中的 OPENAI_API_KEY")
    else:
        print("   ❌ OPENAI_API_KEY: 未设置")
    
    # 检查 OPENAI_BASE_URL（可选）
    openai_base_url = os.getenv("OPENAI_BASE_URL")
    if openai_base_url:
        print(f"   ✅ OPENAI_BASE_URL: {openai_base_url}")
    
    # 检查其他可能的环境变量
    env_vars = ["ANTHROPIC_API_KEY", "GROQ_API_KEY", "AZURE_OPENAI_API_KEY"]
    for var in env_vars:
        value = os.getenv(var)
        if value:
            print(f"   ℹ️  {var}: 已设置 ({len(value)} 字符)")
    
    print("🔍 当前工作目录:", os.getcwd())
    print("🔍 Python路径:")
    for path in sys.path[:5]:
        print(f"   - {path}")

# 在启动时执行环境检查
check_environment()

# 导入工具模块
try:
    from tools.ingest import main as ingest_main
    INGEST_AVAILABLE = True
    print(f"✅ Ingestion tools available: {ingest_main.__name__ if hasattr(ingest_main, '__name__') else 'ingest_main'}")
except ImportError as e:
    INGEST_AVAILABLE = False
    print(f"⚠️  Ingestion tools not available: {e}")
    import traceback
    traceback.print_exc()

try:
    from backend.tools.excel_renderer import generate_complex_excel
    EXPORT_AVAILABLE = True
    print("✅ New Excel Renderer loaded successfully")
except ImportError as e:
    print(f"❌ Excel Renderer import failed: {e}")
    EXPORT_AVAILABLE = False

# 创建FastAPI应用
app = FastAPI(
    title="AI Legal Agent API",
    description="AI法律顾问后端API - 提供合同文件转换和导出功能",
    version="1.0.0"
)

# 添加CORS中间件以支持跨域请求 - 使用最宽松配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源 (localhost:3000, 127.0.0.1:3000, 任意IP)
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有方法 (POST, GET, OPTIONS)
    allow_headers=["*"],  # 允许所有请求头
)
# ==========================================
# 🎟️ 邀请码管理系统 
# ==========================================
INVITE_DB_FILE = os.path.join(BASE_DIR, "invites.json")

def check_usage_limit(invite_code: str) -> tuple[bool, str]:
    """
    检查邀请码逻辑：
    1. 码是否存在？
    2. 是否还有剩余次数？
    3. 扣减次数并保存。
    """
    # 1. 确保邀请码不为空且去空格
    if not invite_code:
        return False, "请输入邀请码"
    
    code = invite_code.strip()

    # 2. 检查数据库文件是否存在
    if not os.path.exists(INVITE_DB_FILE):
        # 如果文件不存在，自动创建一个默认的
        default_data = {"LEGAL2026": {"limit": 5, "used": 0, "note": "默认码"}}
        with open(INVITE_DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, indent=2, ensure_ascii=False)
    
    # 3. 读取当前所有邀请码
    try:
        with open(INVITE_DB_FILE, 'r', encoding='utf-8') as f:
            db = json.load(f)
    except Exception as e:
        print(f"❌ 读取邀请码数据库失败: {e}")
        return False, "系统内部错误：邀请码数据库损坏"

    # 4. 校验码是否存在
    if code not in db:
        return False, "无效的邀请码，请联系管理员获取"
    
    record = db[code]
    
    # 5. 校验次数是否用完
    # 允许 limit 设置为 -1 表示无限次
    if record["limit"] != -1 and record["used"] >= record["limit"]:
        return False, f"该邀请码的使用次数已耗尽（上限 {record['limit']} 次）"

    # 6. 扣减次数（增加 used 计数）并写回文件
    record["used"] += 1
    
    try:
        with open(INVITE_DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(db, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"❌ 写入邀请码数据库失败: {e}")
        # 虽然写回失败，但为了不阻断用户，这里暂且放行，或者你可以选择拦截
        pass

    print(f"🎟️ 邀请码 [{code}] 核销成功。进度: {record['used']}/{record['limit']}")
    return True, "验证通过"


# 全局配置
ALLOWED_EXTENSIONS = {".docx", ".pdf", ".md"}
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def mock_ingest_result(file_path: str):
    """模拟ingest结果（当实际工具不可用时）"""
    base_name = Path(file_path).stem
    output_file = f"{base_name}.md"
    return {
        "success": True,
        "message": f"✅ Mock conversion completed: {Path(file_path).name}",
        "output_path": output_file,
        "content": f"This is a mock conversion result for {Path(file_path).name}.\n\n**Sample Clause 1:** Chinese law governs this agreement.\n~~[Delete: Foreign arbitration]~~"
    }

def validate_file_extension(filename: str) -> bool:
    """验证文件扩展名是否允许"""
    ext = Path(filename).suffix.lower()
    return ext in ALLOWED_EXTENSIONS

@app.get("/")
async def root():
    """根路径 - 返回API基本信息"""
    return {
        "service": "AI Legal Agent Backend",
        "version": "1.0.0",
        "endpoints": [
            {"method": "POST", "path": "/review", "description": "上传合同文件进行转换"},
            {"method": "POST", "path": "/download-excel", "description": "生成并下载Excel文件"},
            {"method": "GET", "path": "/health", "description": "健康检查"}
        ],
        "tools_available": {
            "ingest": INGEST_AVAILABLE,
            "export": EXPORT_AVAILABLE
        }
    }


@app.post("/review")
async def review_contract(
    file: UploadFile = File(...),
    side: str = Form("甲方"),  # 🌟 接收审阅立场，默认为甲方
    invite_code: str = Form("")  # 🌟 新增：接收邀请码
):
    # 1. 校验邀请码
    is_valid, msg = check_usage_limit(invite_code)
    if not is_valid:
        print(f"🚫 访问受阻: {msg}")
        raise HTTPException(status_code=403, detail=msg)
    """
    合同审查API - 统一处理逻辑：接收文件 -> 提取内容 -> AI分析(带立场) -> 返回结构化数据
    """
    print(f"\n📥 **[开始处理]** 收到文件: {file.filename}")
    print(f"⚖️ **[审阅立场]** 当前代表: 【{side}】")
    
    # 1. 验证扩展名
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {file_ext}")

    temp_file_path = None
    try:
        # 2. 保存上传的文件到临时目录
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext, dir=UPLOAD_DIR) as temp_file:
            file_data = await file.read()
            temp_file.write(file_data)
            temp_file_path = temp_file.name
        
        content = ""
        # 3. 内容提取阶段
        if file_ext == '.md':
            with open(temp_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            print(f"🔧 正在调用 Ingest 工具转换 {file_ext}...")
            from tools.ingest import convert_docx_to_md, convert_pdf_to_md
            base_name = Path(temp_file_path).stem
            output_path = Path(temp_file_path).parent / f"{base_name}.md"
            
            success = False
            if file_ext == '.docx':
                success = convert_docx_to_md(temp_file_path, str(output_path))
            elif file_ext == '.pdf':
                success = convert_pdf_to_md(temp_file_path, str(output_path))
            
            if success and output_path.exists():
                with open(output_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                print(f"✅ 转换成功，提取到 {len(content)} 字符")
            else:
                raise Exception(f"文件解析失败，请检查文件是否损坏或加密")

        # 🌟 4. 核心 AI 审查阶段：传入 side 参数
        if not content.strip():
            raise Exception("文件内容为空，无法进行 AI 审查")

        print(f"🤖 **[AI 审查启动]** 正在代表【{side}】进行深度分析...")
        # ⚠️ 注意：这里我们将 side 传给 ai_review.py 的函数
        ai_result = analyze_contract_with_ai(content, file.filename, side=side)
        
        # 5. 构建响应
        if ai_result.get("success"):
            print(f"✅ AI 审查圆满完成: 捕获 {len(ai_result.get('structured_rows', []))} 条修订建议")
            final_response = {
                "success": True,
                "message": f"已完成代表{side}的审查",
                "original_filename": file.filename,
                "content": ai_result.get("content", ""), 
                "structured_rows": ai_result.get("structured_rows", []), 
                "ai_analysis": ai_result.get("analysis", {})
            }
        else:
            print(f"⚠️ AI 审查返回了失败状态")
            final_response = {
                "success": False,
                "message": ai_result.get("message", "AI 分析异常"),
                "content": content 
            }

        return JSONResponse(content=final_response)

    except Exception as e:
        print(f"❌ API 运行异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"success": False, "message": str(e)})
    
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
                print(f"🧹 已清理临时文件: {temp_file_path}")
            except: pass

@app.post("/download-excel")
async def download_excel(request: Request):
    try:
        data = await request.json()
        filename = data.get("filename", "contract_review.xlsx")
        
        # 🌟 核心：优先从请求中获取 ai_review.py 刚生成的 structured_rows
        rows = data.get("structured_rows", [])
        content = data.get("content", "")
        
        print(f"\n📊 **[导出 Excel]** 文件名: {filename}")
        print(f"🔍 初始数据检查: 传入了 {len(rows)} 行结构化数据")

        # 1. 如果没有结构化数据，才启动“救命稻草”解析逻辑
        if not rows and content:
            print("⚠️ 未发现结构化数据，正在尝试从 Markdown 内容解析...")
            import re
            lines = content.strip().split('\n')
            for line in lines:
                if line.count('|') >= 3 and '---' not in line:
                    parts = [p.strip() for p in line.split('|') if p.strip()]
                    if len(parts) >= 3 and "编号" not in parts[0]:
                        # 简单的解析逻辑作为兜底
                        raw_redline = parts[2]
                        tmp = re.sub(r'~~\[删除：.*?\]~~', '', raw_redline)
                        tmp = tmp.replace('**[增加：', '').replace(']**', '')
                        clean_text = tmp.replace('~~', '').replace('**', '').strip()
                        
                        rows.append({
                            "clause_id": parts[0].replace('**', ''),
                            "original_text": parts[1],
                            "redline_markdown": raw_redline,
                            "clean_revised_text": clean_text,
                            "reason": parts[3] if len(parts) > 3 else ""
                        })
            print(f"✅ 兜底解析完成，提取到 {len(rows)} 行数据")

        # 2. 最后的安全门：如果还是没数据，直接报错
        if not rows:
            print("❌ 错误：请求中既没有 structured_rows，解析 content 也失败了")
            return JSONResponse(status_code=400, content={"success": False, "message": "未找到修订数据，请确保审查已完成"})

        # 3. 调用 Excel 渲染引擎
        print(f"🚀 正在调用渲染引擎，处理 {len(rows)} 行数据...")
        excel_io = generate_complex_excel(rows)
        
        import urllib.parse
        encoded_filename = urllib.parse.quote(filename)
        headers = {
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}",
            "Access-Control-Expose-Headers": "Content-Disposition"
        }
        
        return StreamingResponse(
            excel_io, 
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 
            headers=headers
        )

    except Exception as e:
        print(f"❌ Excel 导出异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"success": False, "message": str(e)})

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": "AI Legal Agent Backend",
        "tools_status": {
            "ingest": "available" if INGEST_AVAILABLE else "unavailable",
            "export": "available" if EXPORT_AVAILABLE else "unavailable"
        }
    }

@app.get("/tools/test")
async def test_tools():
    """测试工具模块是否正常工作"""
    test_results = {}
    
    # 测试ingest模块
    if INGEST_AVAILABLE:
        try:
            # 创建一个简单的测试文件
            test_file = Path(UPLOAD_DIR) / "test.txt"
            test_file.write_text("Test content")
            
            # 尝试导入模块（不实际运行）
            from tools.ingest import convert_docx_to_md, convert_pdf_to_md
            test_results["ingest"] = {
                "status": "available",
                "functions": ["convert_docx_to_md", "convert_pdf_to_md", "main"]
            }
            
            # 清理测试文件
            if test_file.exists():
                test_file.unlink()
                
        except Exception as e:
            test_results["ingest"] = {
                "status": "error",
                "error": str(e)
            }
    else:
        test_results["ingest"] = {"status": "not_available"}
    
    # ✅ 新代码（指向你的新工具 excel_renderer）

    try:
        # 这里改成从 backend.tools.excel_renderer 导入你的新函数
        from backend.tools.excel_renderer import generate_complex_excel
        test_results["export"] = {
            "status": "available",
            "functions": ["generate_complex_excel"]  # 记录新函数的名字
        }
    except ImportError as e:
        test_results["export"] = {
            "status": "error",
            "error": f"找不到新工具: {str(e)}"
        }
    except Exception as e:
        test_results["export"] = {
            "status": "error",
            "error": str(e)
        }
  
if __name__ == "__main__":
    # 启动FastAPI服务器
    print("🚀 Starting AI Legal Agent Backend...")
    print(f"📁 Upload directory: {os.path.abspath(UPLOAD_DIR)}")
    print(f"🔧 Tools status - Ingest: {'✅' if INGEST_AVAILABLE else '❌'}, Export: {'✅' if EXPORT_AVAILABLE else '❌'}")
    print("🌐 API endpoints:")
    print("  - GET  /          - API information")
    print("  - POST /review    - Upload contract for review")
    print("  - POST /download-excel - Generate Excel file")
    print("  - GET  /health    - Health check")
    print("  - GET  /tools/test - Test tools availability")
    print("\n📡 Server running on http://localhost:8000")
    print("📚 API documentation: http://localhost:8000/docs")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )