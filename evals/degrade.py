from pathlib import Path

import cv2
import pymupdf as fitz
import numpy as np


def _render(pdf_path: Path, dpi: int = 150):
    with fitz.open(pdf_path) as pdf:
        pix = pdf[0].get_pixmap(dpi=dpi)
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
    return cv2.cvtColor(img, cv2.COLOR_RGB2BGR)


def _noise(img, amount: float):
    noise = np.random.normal(0, amount, img.shape)
    return np.clip(img + noise, 0, 255).astype(np.uint8)


def make_scanned(pdf_path: Path) -> None:
    """Replace the PDF with an image-only version, so there is no text layer."""
    img = _noise(_render(pdf_path), 8)
    _, png = cv2.imencode(".png", img)

    scanned = fitz.open()
    page = scanned.new_page(width=img.shape[1], height=img.shape[0])
    page.insert_image(page.rect, stream=png.tobytes())
    scanned.save(str(pdf_path))
    scanned.close()


def make_photo(pdf_path: Path, out_path: Path) -> None:
    """Save a tilted, blurry, dim JPG that looks like a phone photo."""
    img = _render(pdf_path)
    h, w = img.shape[:2]

    angle = np.random.uniform(-4, 4)
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    img = cv2.warpAffine(img, matrix, (w, h), borderValue=(200, 200, 200))
    img = cv2.GaussianBlur(img, (5, 5), 0)
    img = cv2.convertScaleAbs(img, alpha=np.random.uniform(0.7, 1.0), beta=np.random.uniform(-30, 10))
    img = _noise(img, 12)

    cv2.imwrite(str(out_path), img, [cv2.IMWRITE_JPEG_QUALITY, 70])