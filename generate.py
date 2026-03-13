from fastapi import APIRouter
from ..services.document_parser import extract_text
from ..services.outline_generator import generate_outline


router = APIRouter(prefix="/generate", tags=["generate"])


@router.post("/")
async def generate_presentation(data: dict):
    path = data["path"]

    text = extract_text(path)
    outline = generate_outline(text)

    return {"outline": outline}

