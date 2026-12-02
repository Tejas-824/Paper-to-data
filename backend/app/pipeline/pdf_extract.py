from pathlib import Path

import pymupdf as fitz


def extract_text(path: Path) -> str:
    parts = []
    with fitz.open(path) as pdf:
        for number, page in enumerate(pdf, start=1):
            parts.append(f"--- Page {number} ---\n{page.get_text()}")
    return "\n".join(parts)