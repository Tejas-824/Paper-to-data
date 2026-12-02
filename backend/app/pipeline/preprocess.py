import cv2


def clean_image(img):
    # Tesseract already binarizes well, so heavy filtering only removes detail
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)