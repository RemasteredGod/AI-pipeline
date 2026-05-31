"""Configuration for OCR extraction."""

from dataclasses import dataclass


@dataclass(frozen=True)
class OCRConfig:
    """Runtime options for OCR extraction.

    Attributes:
        provider: OCR engine to use. Supported values are ``tesseract`` and ``easyocr``.
        languages: OCR language identifiers. Tesseract expects values like ``eng``;
            EasyOCR expects values like ``en``.
        dpi: PDF rendering resolution for scanned pages.
        min_pdf_text_chars: Minimum embedded text characters required before skipping
            the scanned-PDF OCR fallback.
        preprocess: Whether to apply image cleanup before OCR.
    """

    provider: str = "tesseract"
    languages: tuple[str, ...] = ("eng",)
    dpi: int = 300
    min_pdf_text_chars: int = 25
    preprocess: bool = True

    def __post_init__(self) -> None:
        provider = self.provider.lower().strip()
        if provider not in {"tesseract", "easyocr"}:
            msg = "provider must be either 'tesseract' or 'easyocr'"
            raise ValueError(msg)
        if self.dpi < 72:
            msg = "dpi must be at least 72"
            raise ValueError(msg)
        if self.min_pdf_text_chars < 0:
            msg = "min_pdf_text_chars must be zero or greater"
            raise ValueError(msg)
        object.__setattr__(self, "provider", provider)
