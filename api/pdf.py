"""PDF 解析 API 路由"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from core.pdf_parser import PDFParser
from models.paper import Paper
import tempfile
import os

router = APIRouter(prefix="/api", tags=["pdf"])

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """上传 PDF 文件并解析"""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="只支持 PDF 文件")
    
    # 保存临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        content = await file.read()
        temp_file.write(content)
        temp_file_path = temp_file.name
    
    try:
        # 解析 PDF
        parser = PDFParser()
        paper = parser.parse(temp_file_path)
        
        # 构建响应
        response = {
            "title": paper.title,
            "authors": paper.authors,
            "abstract": paper.abstract,
            "sections": [
                {
                    "title": section.title,
                    "content": section.content,
                    "subsections": [
                        {
                            "title": subsection.title,
                            "content": subsection.content
                        }
                        for subsection in section.subsections
                    ]
                }
                for section in paper.sections
            ]
        }
        
        return response
    
    finally:
        # 清理临时文件
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)