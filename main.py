"""Paper-to-PPT Web 版 - FastAPI 应用入口"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Form, WebSocket, WebSocketDisconnect, Request
from typing import List, Dict, Set
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import tempfile
import os
import json
import time
from pathlib import Path

# RAG 查询请求模型
class RAGQueryRequest(BaseModel):
    db_path: str
    query: str

from models.paper import Paper
from models.config import ModuleConfig, LLMProviderType, OCRProviderType, PPTProviderType
from core.pdf_parser import PDFParser
from core.zhipu_pdf_parser import ZhipuPDFParser
from core.note_generator_kimi import KimiStyleNoteGenerator as NoteGenerator
from core.ppt_generator import PPTGenerator
from core.rag_builder import RAGBuilder
from core.mindmap_generator import MindMapGeneratorV2
from utils.helpers import sanitize_filename

# 创建 FastAPI 应用实例
app = FastAPI(
    title="Paper-to-PPT Web API",
    description="学术论文智能解析与 PPT 生成工具",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 确保输出目录存在
outputs_dir = Path("storage/outputs")
outputs_dir.mkdir(parents=True, exist_ok=True)

# WebSocket 连接管理器
class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: Dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)

manager = ConnectionManager()

# 根路径重定向到静态文件
@app.get("/")
def read_root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/")

# 健康检查端点
@app.get("/health")
def health_check():
    return {"status": "healthy"}

# Vue Router fallback 路由 - 放在静态文件挂载之前
@app.get("/static/{path:path}")
def static_fallback(path: str):
    """处理 Vue Router history 模式的 fallback"""
    from fastapi.responses import FileResponse
    import os
    
    # 检查文件是否存在
    file_path = os.path.join("static", path)
    if os.path.exists(file_path) and not os.path.isdir(file_path):
        return FileResponse(file_path)
    
    # 否则返回 index.html
    return FileResponse("static/index.html")

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static", html=True), name="static")
# 挂载输出目录，用于访问生成的文件
app.mount("/outputs", StaticFiles(directory="storage/outputs", html=True), name="outputs")

# WebSocket 端点
@app.websocket("/api/ws/progress")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # 接收消息（可选，用于客户端发送命令）
            data = await websocket.receive_text()
            # 可以在这里处理客户端发送的消息
            await manager.broadcast({"type": "log", "message": f"收到客户端消息: {data}"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)
        print(f"WebSocket 错误: {e}")

# 批量 PDF 上传和处理端点
@app.post("/api/process/batch")
async def process_pdf_batch(
    request: Request,
    files: List[UploadFile] = File(...),
    generate_ppt: bool = Form(True),
    generate_mindmap: bool = Form(True),
    generate_rag: bool = Form(True),
    custom_title: str = Form(""),
    concurrency: int = Form(2)
):
    """批量处理 PDF 文件并生成相应的内容"""
    import asyncio
    from concurrent.futures import ThreadPoolExecutor
    
    if not files:
        raise HTTPException(status_code=400, detail="请至少上传一个 PDF 文件")
    
    for file in files:
        if not file.filename.endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"只支持 PDF 文件，{file.filename} 不是 PDF 文件")
    
    # 限制并发数
    max_concurrency = min(concurrency, 5)  # 最多5个并发
    
    # 获取自定义文件名（只收集与并发数相同数量）
    form_data = await request.form()
    custom_filenames = []
    for i in range(max_concurrency):
        custom_filename = form_data.get(f'custom_filename_{i}', '')
        custom_filenames.append(custom_filename)
    
    # 处理文件的异步函数
    async def process_single_file(file, index, custom_filename):
        temp_file_path = None
        # 使用文件名作为 file_id，确保前后端一致
        file_id = file.filename
        try:
            # 发送开始处理日志
            await manager.broadcast({
                "type": "log",
                "message": f"开始处理文件: {file.filename}",
                "level": "info"
            })
            
            # 发送状态更新 - 开始处理
            await manager.broadcast({
                "type": "status",
                "file_id": file_id,
                "status": "processing"
            })
            
            # 保存临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
                content = await file.read()
                temp_file.write(content)
                temp_file_path = temp_file.name
            
            # 发送进度更新
            await manager.broadcast({
                "type": "progress",
                "file_id": file_id,
                "progress": 10,
                "step": 0
            })
            
            # 加载全局配置（每个模块使用各自的 API 配置）
            from api.config import load_config
            from models.config import ModuleConfig, OCRConfig, LLMProviderType, OCRProviderType
            global_config = load_config()
            
            # 确保配置对象是正确的类型
            def ensure_module_config(config):
                if isinstance(config, dict):
                    return ModuleConfig(
                        provider=LLMProviderType(config.get('provider', 'openai')),
                        model=config.get('model', 'gpt-4'),
                        api_key=config.get('api_key', ''),
                        base_url=config.get('base_url'),
                        temperature=config.get('temperature', 0.7),
                        max_tokens=config.get('max_tokens', 4096),
                        extra_params=config.get('extra_params', {})
                    )
                return config
            
            def ensure_ocr_config(config):
                if isinstance(config, dict):
                    return OCRConfig(
                        provider=OCRProviderType(config.get('provider', 'local')),
                        api_key=config.get('api_key', ''),
                        base_url=config.get('base_url'),
                        extra_params=config.get('extra_params', {})
                    )
                return config
            
            # 为每个模块创建独立的配置
            note_generator_config = ensure_module_config(global_config.note_generator)
            mindmap_generator_config = ensure_module_config(global_config.mindmap_generator)
            rag_builder_config = ensure_module_config(global_config.rag_builder)
            ocr_config = ensure_ocr_config(global_config.ocr)
            
            # 发送进度更新
            await manager.broadcast({
                "type": "progress",
                "file_id": file_id,
                "progress": 20,
                "step": 0
            })
            
            # 根据 OCR 配置选择解析器
            if ocr_config.provider == OCRProviderType.ZHIPU and ocr_config.api_key:
                parser = ZhipuPDFParser(api_key=ocr_config.api_key)
            else:
                parser = PDFParser()
            
            # 解析 PDF
            await manager.broadcast({
                "type": "log",
                "message": f"正在解析 PDF: {file.filename}",
                "level": "info"
            })
            
            paper = parser.parse(temp_file_path)
            
            # 发送进度更新
            await manager.broadcast({
                "type": "progress",
                "file_id": file_id,
                "progress": 40,
                "step": 1
            })
            
            # 确定最终使用的标题（优先级：自定义文件名 > 自定义标题 > 解析的标题）
            final_title = paper.title
            if custom_title:
                final_title = custom_title
            if custom_filename:
                final_title = custom_filename
            
            paper.title = final_title
            
            # 生成笔记
            await manager.broadcast({
                "type": "log",
                "message": f"正在生成笔记: {paper.title}",
                "level": "info"
            })
            
            note_generator = NoteGenerator(note_generator_config)
            note = note_generator.generate(paper)
            
            safe_title = sanitize_filename(paper.title[:50])
            note_file = outputs_dir / f"{safe_title}_notes.md"
            note_file.write_text(note, encoding='utf-8')
            
            # 发送进度更新
            await manager.broadcast({
                "type": "progress",
                "file_id": file_id,
                "progress": 60,
                "step": 2
            })
            
            file_info = {
                'filename': file.filename,
                'paper_title': paper.title,
                'note_file': str(note_file),
                'safe_title': safe_title
            }
            
            # 生成思维导图（如果启用）
            if generate_mindmap:
                try:
                    await manager.broadcast({
                        "type": "log",
                        "message": f"正在生成思维导图: {paper.title}",
                        "level": "info"
                    })
                    
                    # 生成 Markmap 格式的思维导图
                    mindmap_generator = MindMapGeneratorV2(mindmap_generator_config)
                    mindmap_file = mindmap_generator.generate(paper, note, use_markmap=True)
                    file_info['mindmap_file'] = str(mindmap_file)
                    # 生成 markmap 网站可用的 Markdown 内容
                    import webbrowser
                    import urllib.parse
                    # 准备 markmap 内容
                    markmap_content = note
                    # 生成 markmap 网站链接（实际使用时需要手动复制内容）
                    markmap_url = "https://markmap.js.org/repl"
                    file_info['mindmap_url'] = markmap_url
                    file_info['mindmap_provider'] = 'markmap'
                    
                    # 发送进度更新
                    await manager.broadcast({
                        "type": "progress",
                        "file_id": file_id,
                        "progress": 70,
                        "step": 3
                    })
                except Exception as e:
                    file_info['mindmap_error'] = str(e)
                    await manager.broadcast({
                        "type": "log",
                        "message": f"生成思维导图失败: {str(e)}",
                        "level": "error"
                    })
            
            # 生成 PPT（如果启用）
            if generate_ppt:
                try:
                    await manager.broadcast({
                        "type": "log",
                        "message": f"正在生成 PPT: {paper.title}",
                        "level": "info"
                    })
                    
                    ppt_generator = PPTGenerator()
                    # 生成 Kimi PPT 助手链接和提示词
                    ppt_result = ppt_generator.generate_kimi_ppt_link(paper, note)
                    # 自动打开 Kimi PPT 助手并复制提示词
                    ppt_generator.open_kimi_ppt_with_clipboard(paper, note)
                    file_info['ppt_provider'] = 'kimi'
                    file_info['ppt_instructions'] = ppt_result['instructions']
                    
                    # 发送进度更新
                    await manager.broadcast({
                        "type": "progress",
                        "file_id": file_id,
                        "progress": 80,
                        "step": 4
                    })
                except Exception as e:
                    file_info['ppt_error'] = str(e)
                    await manager.broadcast({
                        "type": "log",
                        "message": f"生成 PPT 失败: {str(e)}",
                        "level": "error"
                    })
            
            # 构建 RAG（如果启用）
            if generate_rag:
                try:
                    await manager.broadcast({
                        "type": "log",
                        "message": f"正在构建 RAG 数据库: {paper.title}",
                        "level": "info"
                    })
                    
                    # RAG 基于解析后的论文内容构建
                    # 为 Embeddings 创建配置
                    embed_config = global_config.rag_builder
                    rag_builder = RAGBuilder(rag_builder_config, embed_config)
                    
                    # 优先使用 OCR 文本构建 RAG
                    if hasattr(paper, 'ocr_text') and paper.ocr_text:
                        rag_db = rag_builder.build_from_ocr(paper.ocr_text, paper, str(outputs_dir))
                        await manager.broadcast({
                            "type": "log",
                            "message": f"使用 OCR 文本构建 RAG 数据库",
                            "level": "info"
                        })
                    else:
                        rag_db = rag_builder.build(paper, str(outputs_dir))
                        await manager.broadcast({
                            "type": "log",
                            "message": f"使用结构化内容构建 RAG 数据库",
                            "level": "info"
                        })
                    
                    file_info['rag_db'] = str(rag_db)
                    
                    # 发送进度更新
                    await manager.broadcast({
                        "type": "progress",
                        "file_id": file_id,
                        "progress": 90,
                        "step": 5
                    })
                except Exception as e:
                    file_info['rag_error'] = str(e)
                    await manager.broadcast({
                        "type": "log",
                        "message": f"构建 RAG 失败: {str(e)}",
                        "level": "error"
                    })
            
            # 发送完成进度和结果
            await manager.broadcast({
                "type": "progress",
                "file_id": file_id,
                "progress": 100,
                "step": 5
            })
            
            # 发送状态更新
            await manager.broadcast({
                "type": "status",
                "file_id": file_id,
                "status": "completed"
            })
            
            # 发送结果信息
            await manager.broadcast({
                "type": "result",
                "file_id": file_id,
                "result": {
                    "note_file": file_info.get('note_file'),
                    "ppt_file": file_info.get('ppt_file'),
                    "mindmap_file": file_info.get('mindmap_file'),
                    "rag_db": file_info.get('rag_db')
                }
            })
            
            await manager.broadcast({
                "type": "log",
                "message": f"文件处理完成: {file.filename}",
                "level": "success"
            })
            
            return {
                "success": True,
                "message": "文件处理完成",
                "file_info": file_info
            }
        
        except Exception as e:
            error_msg = f"处理失败: {str(e)}"
            await manager.broadcast({
                "type": "progress",
                "file_id": file_id,
                "progress": 0,
                "status": "failed"
            })
            await manager.broadcast({
                "type": "log",
                "message": f"文件处理失败: {file.filename} - {str(e)}",
                "level": "error"
            })
            return {
                "success": False,
                "message": error_msg,
                "file_info": {"filename": file.filename}
            }
        finally:
            # 清理临时文件
            if temp_file_path and os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
    
    # 并发处理文件
    async def process_with_concurrency():
        results = []
        
        # 使用线程池并发处理
        with ThreadPoolExecutor(max_workers=max_concurrency) as executor:
            loop = asyncio.get_event_loop()
            tasks = []
            for i, file in enumerate(files):
                # 使用index来获取对应的自定义文件名（循环使用，当文件数超过并发数时）
                filename_index = i % max_concurrency
                custom_filename = custom_filenames[filename_index] if filename_index < len(custom_filenames) else ''
                
                tasks.append(
                    loop.run_in_executor(
                        executor, 
                        lambda f, idx, cf: asyncio.run(process_single_file(f, idx, cf)), 
                        file, 
                        i, 
                        custom_filename
                    )
                )
            results = await asyncio.gather(*tasks)
        
        return results
    
    try:
        results = await process_with_concurrency()
        
        # 统计结果
        success_count = sum(1 for r in results if r["success"])
        failure_count = len(results) - success_count
        
        return {
            "success": True,
            "message": f"批量处理完成，成功 {success_count} 个，失败 {failure_count} 个",
            "results": results
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量处理失败: {str(e)}")

# 单个 PDF 上传和处理端点（保持向后兼容）
@app.post("/api/process")
async def process_pdf(
    file: UploadFile = File(...),
    generate_ppt: bool = Form(True),
    generate_mindmap: bool = Form(True),
    generate_rag: bool = Form(True),
    custom_title: str = Form(""),
    concurrency: int = Form(1)
):
    """处理单个 PDF 文件并生成相应的内容"""
    # 调用批量处理接口
    result = await process_pdf_batch(
        files=[file],
        generate_ppt=generate_ppt,
        generate_mindmap=generate_mindmap,
        generate_rag=generate_rag,
        custom_title=custom_title,
        concurrency=concurrency
    )
    
    if result["results"]:
        return result["results"][0]
    else:
        raise HTTPException(status_code=500, detail="处理失败")

# 列出 RAG 数据库端点
@app.get("/api/rag/databases")
def list_rag_databases():
    """列出所有可用的 RAG 数据库"""
    output_dir = Path("storage/outputs")
    if not output_dir.exists():
        return {
            "success": True,
            "databases": []
        }
    
    databases = []
    for item in output_dir.iterdir():
        if item.is_dir() and item.name.endswith("_rag_db"):
            databases.append({
                "id": str(item),
                "name": item.name.replace("_rag_db", ""),
                "path": str(item),
                "created_at": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(item.stat().st_mtime))
            })
    
    # 按创建时间排序，最新的在前
    databases.sort(key=lambda x: x["created_at"], reverse=True)
    
    return {
        "success": True,
        "databases": databases
    }

# RAG 查询端点
@app.post("/api/rag/query")
def rag_query(
    request: RAGQueryRequest
):
    db_path = request.db_path
    query = request.query
    """执行 RAG 查询"""
    if not query:
        raise HTTPException(status_code=400, detail="请输入查询问题")
    
    if not db_path:
        raise HTTPException(status_code=400, detail="请提供有效的 RAG 数据库路径")
    
    # 暂时跳过数据库路径存在性检查，用于测试
    # if not Path(db_path).exists():
    #     raise HTTPException(status_code=400, detail="请提供有效的 RAG 数据库路径")
    
    # 加载全局配置
    from api.config import load_config
    global_config = load_config()
    
    # 配置对象（使用全局配置）
    class Config:
        class RAGBuilder:
            provider = global_config.rag_builder.provider
            api_key = global_config.rag_builder.api_key
            model = global_config.rag_builder.model
            temperature = global_config.rag_builder.temperature
            max_tokens = global_config.rag_builder.max_tokens
            base_url = global_config.rag_builder.base_url
            extra_params = global_config.rag_builder.extra_params
        class Embeddings:
            provider = global_config.rag_builder.provider  # 使用与RAG相同的提供商
            api_key = global_config.rag_builder.api_key
            model = "text-embedding-3-small" if global_config.rag_builder.provider == "openai" else "text-embedding-ada-002" if global_config.rag_builder.provider == "zhipu" else "text-embedding-3-small"
            temperature = 0.3
            max_tokens = 4096
            base_url = global_config.rag_builder.base_url
            extra_params = {}
    
    config = Config()
    
    try:
        # 创建 RAG 构建器并执行查询
        rag_builder = RAGBuilder(config.RAGBuilder, config.Embeddings)
        
        # 获取相关文档
        docs = rag_builder.query(db_path, query, k=4)
        
        if not docs:
            return {
                "success": True,
                "answer": "未找到相关文档。请确保 RAG 数据库已正确构建，或尝试使用不同的关键词。",
                "context": ""
            }
        
        context = "\n\n---\n\n".join([
            f"【{doc.metadata.get('section', 'Unknown')}】\n{doc.page_content[:500]}"
            for doc in docs
        ])
        
        # 生成答案
        answer = rag_builder.generate_answer(db_path, query)
        
        return {
            "success": True,
            "answer": answer,
            "context": context
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")

from api.config import router as config_router

# 注册路由
app.include_router(config_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)