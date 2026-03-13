from fastapi import APIRouter, UploadFile, File
import os
import shutil


router = APIRouter(prefix="/upload", tags=["upload"])

UPLOAD_DIR = "storage/uploads"


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"filename": file.filename, "path": file_path}

