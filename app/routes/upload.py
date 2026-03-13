from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import shutil
from pathlib import Path

router = APIRouter(prefix="/upload", tags=["upload"])

# Use project root so uploads work regardless of cwd
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = str(_PROJECT_ROOT / "storage" / "uploads")


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename or not file.filename.strip():
        raise HTTPException(status_code=400, detail="Filename is required.")
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    safe_name = os.path.basename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, safe_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"filename": file.filename, "path": file_path}
