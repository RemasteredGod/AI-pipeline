"""OCR provider adapters."""

from importlib.util import find_spec

from typing import Any

from .config import OCRConfig


def extract_text_from_image(image: Any, config: OCRConfig) -> tuple[str, float | None]:
    """Extract text from an image using the configured OCR provider."""

    if config.provider == "easyocr":
        return _extract_with_easyocr(image, config)
    return _extract_with_tesseract(image, config)


def _extract_with_tesseract(image: Any, config: OCRConfig) -> tuple[str, float | None]:
    if find_spec("pytesseract") is None:
        msg = "pytesseract is not installed. Install with: pip install pytesseract"
        raise RuntimeError(msg)

    import pytesseract

    language_arg = "+".join(config.languages)
    data = pytesseract.image_to_data(
        image,
        lang=language_arg,
        output_type=pytesseract.Output.DICT,
        config="--oem 3 --psm 6",
    )
    words = [word for word in data.get("text", []) if word and word.strip()]
    confidences = []
    for raw_confidence in data.get("conf", []):
        confidence = float(raw_confidence)
        if confidence >= 0:
            confidences.append(confidence)
    average_confidence = sum(confidences) / len(confidences) if confidences else None
    return " ".join(words), average_confidence


def _extract_with_easyocr(image: Any, config: OCRConfig) -> tuple[str, float | None]:
    if find_spec("easyocr") is None:
        msg = "easyocr is not installed. Install with: pip install '.[handwriting]'"
        raise RuntimeError(msg)

    import easyocr
    import numpy as np

    languages = [language.replace("eng", "en") for language in config.languages]
    reader = easyocr.Reader(languages, gpu=False)
    results = reader.readtext(np.array(image), detail=1, paragraph=True)
    text_parts = []
    confidences = []
    for result in results:
        if len(result) >= 2:
            text_parts.append(str(result[1]))
        if len(result) >= 3:
            confidences.append(float(result[2]) * 100)
    average_confidence = sum(confidences) / len(confidences) if confidences else None
    return "\n".join(text_parts), average_confidence
