import os

import PyPDF2


def extract_text(file_path: str) -> str:
    text = ""
    if not file_path or not isinstance(file_path, str):
        raise ValueError("file_path must be a non-empty string.")
    file_path = file_path.strip()
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_path.lower().endswith(".pdf"):
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted
    else:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

    return text
