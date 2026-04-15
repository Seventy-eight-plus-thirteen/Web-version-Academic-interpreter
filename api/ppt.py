"""PPT 生成 API 路由"""
from fastapi import APIRouter, HTTPException
from core.ppt_generator import PPTGenerator
from models.paper import Paper

router = APIRouter(prefix="/api/generate", tags=["ppt"])

@router.post("/ppt")
async def generate_ppt(paper_data: dict):
    """生成 PPT（跳转到 Kimi PPT 助手）"""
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
        
        # 生成 PPT 提示词
        generator = PPTGenerator()
        ppt_prompt = generator.generate(paper)
        
        return {
            "prompt": ppt_prompt,
            "kimi_url": "https://kimi.moonshot.cn/ppt"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成 PPT 失败: {str(e)}")