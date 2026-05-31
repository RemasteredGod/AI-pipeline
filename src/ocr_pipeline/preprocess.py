"""Image preprocessing utilities for better OCR results."""

from importlib.util import find_spec

from typing import Any


def prepare_image(image: Any, enabled: bool = True) -> Any:
    """Return an OCR-friendly image.

    The function always applies EXIF orientation correction and grayscale conversion.
    If OpenCV and NumPy are installed, it also denoises and thresholds the image.
    """

    if find_spec("PIL") is None:
        msg = "Pillow is not installed. Install with: pip install Pillow"
        raise RuntimeError(msg)

    from PIL import Image, ImageOps

    corrected = ImageOps.exif_transpose(image)
    grayscale = corrected.convert("L")
    if not enabled or find_spec("cv2") is None or find_spec("numpy") is None:
        return grayscale

    import cv2
    import numpy as np

    array = np.array(grayscale)
    denoised = cv2.medianBlur(array, 3)
    thresholded = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11,
    )
    return Image.fromarray(thresholded)
