from pathlib import Path

import pymupdf as fitz

# if a page has fewer characters than this, we treat it as an image
MIN_CHARS_PER_PAGE = 30


def detect_kind(path: Path) -> str:
    if path.suffix.lower() != ".pdf":
        return "photo"

    with fitz.open(path) as pdf:
        total_chars = sum(len(page.get_text().strip()) for page in pdf)
        pages = max(pdf.page_count, 1)

    return "digital" if total_chars / pages >= MIN_CHARS_PER_PAGE else "scanned"