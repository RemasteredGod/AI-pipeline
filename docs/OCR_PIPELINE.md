# Image, Handwriting, and PDF OCR Pipeline

## Goal

The pipeline accepts a single file path and returns normalized extracted text. It supports standalone images, handwritten material, digitally generated PDFs, and scanned PDFs containing page images.

## Processing flow

1. **Input detection**: inspect the file extension and route supported images directly to OCR while routing PDFs through the PDF extractor.
2. **PDF text pass**: attempt embedded text extraction first. This is fast and preserves text order for born-digital PDFs.
3. **Scanned PDF fallback**: render PDF pages to images when embedded text is missing or too short, then OCR each page image.
4. **Image preprocessing**: normalize orientation, convert to grayscale, denoise, threshold, and optionally deskew before OCR.
5. **OCR provider**: run either Tesseract for general OCR or EasyOCR for handwriting-heavy material.
6. **Post-processing**: normalize whitespace, merge pages, and return per-page metadata.

## Recommended dependencies

Python packages:

```bash
pip install -e ".[preprocess,handwriting]"
```

System packages:

```bash
sudo apt-get install -y tesseract-ocr poppler-utils
```

Optional language packs improve multilingual extraction. For example, install `tesseract-ocr-spa` for Spanish on Debian-based systems.

## OCR provider selection

| Provider | Best for | Notes |
| --- | --- | --- |
| `tesseract` | printed text, forms, screenshots, scanned documents | Requires the Tesseract binary and language data. |
| `easyocr` | handwriting and natural scene text | Install with `pip install -e ".[handwriting]"`; slower but often better for handwritten content. |

## Accuracy checklist

- Use 300 DPI for normal documents and 400 DPI for small text.
- Prefer lossless images such as PNG or TIFF when possible.
- Crop away borders, shadows, and unrelated background content.
- Use the correct OCR language pack.
- For handwriting, test `--provider easyocr` and compare output against `--provider tesseract`.
- Keep per-page OCR output so low-confidence pages can be reviewed manually.

## Production hardening

- Store the original file, rendered page images, raw OCR output, and normalized final text for auditability.
- Add a confidence threshold that routes poor pages to manual review.
- Run extraction asynchronously for large PDFs because rendering and OCR are CPU-intensive.
- Apply document-specific post-processors for invoices, forms, prescriptions, or identity documents.
- Monitor extraction latency, provider failures, and language-specific accuracy.

## Example command

```bash
ocr-pipeline input.pdf --output extracted.txt --provider tesseract --dpi 300 --languages eng
```
