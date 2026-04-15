"""笔记生成 API 路由"""
from fastapi import APIRouter, HTTPException
from core.note_generator import NoteGenerator
from models.paper import Paper
import json

router = APIRouter(prefix="/api/generate", tags=["note"])

@router.post("/note")
async def generate_note(paper_data: dict):
    """生成中文 Wiki 风格笔记"""
    try:
        # 构建 Paper 对象
        paper = Paper(
            title=paper_data.get("title", ""),
            authors=paper_data.get("authors", []),
            abstract=paper_data.get("abstract", ""),
            sections=[],
            file_path="",
            total_pages=0
        )
        
        # 生成笔记
        generator = NoteGenerator()
        note = generator.generate(paper)
        
        return {
            "note": note
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成笔记失败: {str(e)}")