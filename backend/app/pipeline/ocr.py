from pathlib import Path

import cv2
import fitz
import numpy as np
import pytesseract

from app.config import settings
from app.pipeline.preprocess import clean_image

pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd


def _load_images(path: Path):
    if path.suffix.lower() == ".pdf":
        with fitz.open(path) as pdf:
            for page in pdf:
                png = page.get_pixmap(dpi=200).tobytes("png")
                yield cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)
    else:
        yield cv2.imread(str(path))


def _read(img, lang: str) -> str:
    return pytesseract.image_to_string(img, lang=lang)


def ocr_text(path: Path) -> str:
    parts = []
    for number, img in enumerate(_load_images(path), start=1):
        cleaned = clean_image(img)
        try:
            text = _read(cleaned, "eng+hin")
        except pytesseract.TesseractError:
            text = _read(cleaned, "eng")  # Hindi data not installed
        parts.append(f"--- Page {number} ---\n{text}")
    return "\n".join(parts)