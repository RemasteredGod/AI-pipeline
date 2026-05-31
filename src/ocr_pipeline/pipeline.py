"""High-level OCR pipeline orchestration."""

from importlib.util import find_spec
from pathlib import Path

from .config import OCRConfig
from .postprocess import normalize_text
from .preprocess import prepare_image
from .providers import extract_text_from_image
from .types import OCRPageResult, OCRResult

SUPPORTED_IMAGE_EXTENSIONS = {".bmp", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}
PDF_EXTENSION = ".pdf"


class OCRPipeline:
    """Extract text from images, handwriting, and PDFs."""

    def __init__(self, config: OCRConfig | None = None) -> None:
        self.config = config or OCRConfig()

    def extract(self, source: str | Path) -> OCRResult:
        """Extract text from an image or PDF path."""

        source_path = Path(source)
        self._validate_source(source_path)

        suffix = source_path.suffix.lower()
        if suffix == PDF_EXTENSION:
            pages = self._extract_pdf(source_path)
        elif suffix in SUPPORTED_IMAGE_EXTENSIONS:
            pages = (self._extract_image(source_path),)
        else:
            supported = ", ".join(sorted(SUPPORTED_IMAGE_EXTENSIONS | {PDF_EXTENSION}))
            msg = f"Unsupported file type '{suffix}'. Supported extensions: {supported}"
            raise ValueError(msg)

        combined_text = normalize_text("\n\n".join(page.text for page in pages if page.text))
        return OCRResult(text=combined_text, pages=pages, source_path=str(source_path))

    def _extract_image(self, source_path: Path, page_number: int | None = None) -> OCRPageResult:
        if find_spec("PIL") is None:
            msg = "Pillow is not installed. Install with: pip install Pillow"
            raise RuntimeError(msg)

        from PIL import Image

        with Image.open(source_path) as image:
            prepared = prepare_image(image, enabled=self.config.preprocess)
            text, confidence = extract_text_from_image(prepared, self.config)
        return OCRPageResult(
            text=normalize_text(text),
            page_number=page_number,
            source_type="image",
            confidence=confidence,
            metadata={"path": str(source_path)},
        )

    def _extract_pdf(self, source_path: Path) -> tuple[OCRPageResult, ...]:
        embedded_pages = self._extract_embedded_pdf_text(source_path)
        embedded_chars = sum(len(page.text.strip()) for page in embedded_pages)
        if embedded_chars >= self.config.min_pdf_text_chars:
            return embedded_pages
        return self._extract_scanned_pdf(source_path)

    def _extract_embedded_pdf_text(self, source_path: Path) -> tuple[OCRPageResult, ...]:
        if find_spec("pypdf") is None:
            return ()

        from pypdf import PdfReader

        reader = PdfReader(str(source_path))
        pages = []
        for index, page in enumerate(reader.pages, start=1):
            text = normalize_text(page.extract_text() or "")
            if text:
                pages.append(
                    OCRPageResult(
                        text=text,
                        page_number=index,
                        source_type="pdf_text",
                        metadata={"path": str(source_path)},
                    )
                )
        return tuple(pages)

    def _extract_scanned_pdf(self, source_path: Path) -> tuple[OCRPageResult, ...]:
        if find_spec("pdf2image") is None:
            msg = "pdf2image is not installed. Install with: pip install pdf2image"
            raise RuntimeError(msg)

        from pdf2image import convert_from_path

        rendered_pages = convert_from_path(str(source_path), dpi=self.config.dpi)
        results = []
        for index, image in enumerate(rendered_pages, start=1):
            prepared = prepare_image(image, enabled=self.config.preprocess)
            text, confidence = extract_text_from_image(prepared, self.config)
            results.append(
                OCRPageResult(
                    text=normalize_text(text),
                    page_number=index,
                    source_type="pdf_image",
                    confidence=confidence,
                    metadata={"path": str(source_path), "dpi": str(self.config.dpi)},
                )
            )
        return tuple(results)

    @staticmethod
    def _validate_source(source_path: Path) -> None:
        if not source_path.exists():
            msg = f"Input file does not exist: {source_path}"
            raise FileNotFoundError(msg)
        if not source_path.is_file():
            msg = f"Input path is not a file: {source_path}"
            raise ValueError(msg)
