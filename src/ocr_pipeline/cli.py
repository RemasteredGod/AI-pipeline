"""Command line interface for the OCR pipeline."""

import argparse
from pathlib import Path

from .config import OCRConfig
from .pipeline import OCRPipeline


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""

    parser = argparse.ArgumentParser(description="Extract text from images, handwriting, and PDFs.")
    parser.add_argument("input", help="Path to an image or PDF file.")
    parser.add_argument("--output", "-o", help="Optional path for the extracted text file.")
    parser.add_argument(
        "--provider",
        choices=("tesseract", "easyocr"),
        default="tesseract",
        help="OCR provider. Use easyocr for handwriting-heavy inputs.",
    )
    parser.add_argument(
        "--languages",
        nargs="+",
        default=["eng"],
        help="OCR languages, for example: eng spa or en for EasyOCR.",
    )
    parser.add_argument("--dpi", type=int, default=300, help="PDF rendering DPI for scanned PDFs.")
    parser.add_argument(
        "--no-preprocess",
        action="store_true",
        help="Disable image normalization, denoising, and thresholding.",
    )
    parser.add_argument(
        "--min-pdf-text-chars",
        type=int,
        default=25,
        help="Minimum embedded PDF text characters before scanned OCR fallback is skipped.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run OCR extraction from the command line."""

    args = build_parser().parse_args(argv)
    config = OCRConfig(
        provider=args.provider,
        languages=tuple(args.languages),
        dpi=args.dpi,
        min_pdf_text_chars=args.min_pdf_text_chars,
        preprocess=not args.no_preprocess,
    )
    result = OCRPipeline(config).extract(args.input)

    if args.output:
        Path(args.output).write_text(result.text, encoding="utf-8")
    else:
        print(result.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
