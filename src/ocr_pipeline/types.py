"""Typed OCR result objects."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class OCRPageResult:
    """Text and metadata for one extracted image or PDF page."""

    text: str
    page_number: int | None = None
    source_type: str = "image"
    confidence: float | None = None
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class OCRResult:
    """Combined OCR output for a file."""

    text: str
    pages: tuple[OCRPageResult, ...]
    source_path: str
