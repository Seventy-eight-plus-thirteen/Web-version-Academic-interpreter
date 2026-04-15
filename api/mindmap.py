"""思维导图生成 API 路由"""
from fastapi import APIRouter, HTTPException
from core.mindmap_generator import MindMapGeneratorV2
from models.paper import Paper

router = APIRouter(prefix="/api/generate", tags=["mindmap"])

@router.post("/mindmap")
async def generate_mindmap(paper_data: dict):
    """生成 Markmap 格式思维导图"""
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
        
        # 生成思维导图
        generator = MindMapGeneratorV2()
        mindmap = generator.generate(paper, use_markmap=True)
        
        return {
            "mindmap": mindmap
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成思维导图失败: {str(e)}")