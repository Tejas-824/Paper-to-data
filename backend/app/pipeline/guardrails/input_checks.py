from pathlib import Path

import pymupdf as fitz  # PyMuPDF

from app.config import settings

ALLOWED = {".pdf", ".jpg", ".jpeg", ".png"}


def check_upload(filename: str, size_bytes: int) -> None:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED:
        raise ValueError("Only PDF, JPG and PNG files are allowed")
    if size_bytes > settings.max_file_mb * 1024 * 1024:
        raise ValueError(f"File is bigger than {settings.max_file_mb} MB")
    if size_bytes == 0:
        raise ValueError("File is empty")


def check_pdf(path: Path) -> None:
    # only called for PDFs: must open, no password, not too many pages
    try:
        with fitz.open(path) as pdf:
            if pdf.needs_pass:
                raise ValueError("Password protected PDFs are not supported")
            if pdf.page_count > settings.max_pages:
                raise ValueError(f"PDF has more than {settings.max_pages} pages")
    except fitz.FileDataError:
        raise ValueError("This PDF is corrupted and cannot be opened")