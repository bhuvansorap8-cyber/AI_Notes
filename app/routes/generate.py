from fastapi import APIRouter, HTTPException
from app.services.document_parser import extract_text
from app.services.outline_generator import generate_outline

router = APIRouter(prefix="/generate", tags=["generate"])


@router.post("/")
async def generate_presentation(data: dict):
    """Generate outline or student explanation from either a file path or pasted text."""
    path = data.get("path")
    text = data.get("text")
    mode = data.get("mode") or "notes"

    # Prefer direct text if provided
    if text is not None and isinstance(text, str) and text.strip():
        input_text = text.strip()
    elif path and isinstance(path, str):
        try:
            input_text = extract_text(path)
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except (ValueError, OSError) as e:
            raise HTTPException(status_code=422, detail=f"Could not read file: {e}")
    else:
        raise HTTPException(
            status_code=400,
            detail="Provide either 'path' (file path from upload) or 'text' (pasted content) in the request body.",
        )

    try:
        outline = generate_outline(input_text, mode=mode)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Outline generation failed: {e}")

    return {"outline": outline}
