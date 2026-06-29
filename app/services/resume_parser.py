import pdfplumber
import os
from fastapi import HTTPException


ALLOWED_EXTENSIONS = {".pdf"}
MAX_FILE_SIZE_MB = 5
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


def validate_file(file_path: str, original_filename: str) -> None:
    ext = os.path.splitext(original_filename)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    file_size = os.path.getsize(file_path)
    if file_size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds {MAX_FILE_SIZE_MB}MB limit."
        )


def extract_text_from_pdf(file_path: str) -> str:
    try:
        text_pages = []

        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_pages.append(page_text.strip())

        full_text = "\n\n".join(text_pages)

        if not full_text.strip():
            raise HTTPException(
                status_code=422,
                detail="Could not extract text from PDF. The file may be scanned or image-based."
            )

        return full_text

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {str(e)}")


def parse_resume(file_path: str, original_filename: str) -> str:
    validate_file(file_path, original_filename)
    return extract_text_from_pdf(file_path)
