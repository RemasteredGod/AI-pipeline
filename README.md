# OCR Pipeline

This repository provides a production-ready starting point for extracting text from:

- regular images (`.png`, `.jpg`, `.jpeg`, `.tif`, `.tiff`, `.bmp`, `.webp`),
- handwritten notes and forms, and
- PDFs, including scanned PDFs where each page is an image.

The pipeline first tries to read embedded PDF text when available, then falls back to page rendering plus OCR for scanned or image-heavy PDFs. Images are normalized before OCR to improve extraction quality.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[preprocess,handwriting,dev]"
```

System tools are also required for the default OCR path:

- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) for image OCR.
- [Poppler](https://poppler.freedesktop.org/) for rendering PDF pages through `pdf2image`.

On Ubuntu/Debian:

```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr poppler-utils
```

## CLI usage

Extract text from an image:

```bash
ocr-pipeline ./samples/note.jpg --output note.txt
```

Extract text from a PDF, including scanned pages:

```bash
ocr-pipeline ./samples/scanned-document.pdf --output document.txt --dpi 300
```

Use the handwriting-oriented OCR provider when EasyOCR is installed:

```bash
ocr-pipeline ./samples/handwriting.png --provider easyocr --languages en
```

## Python usage

```python
from ocr_pipeline import OCRConfig, OCRPipeline

pipeline = OCRPipeline(OCRConfig(provider="tesseract", dpi=300, languages=("eng",)))
result = pipeline.extract("document.pdf")

print(result.text)
for page in result.pages:
    print(page.page_number, page.source_type, page.confidence)
```

## Documentation

See [`docs/OCR_PIPELINE.md`](docs/OCR_PIPELINE.md) for architecture, installation, troubleshooting, and recommended production workflow.
