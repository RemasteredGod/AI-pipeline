import pytest

from ocr_pipeline import OCRPipeline


def test_missing_file_raises_file_not_found() -> None:
    with pytest.raises(FileNotFoundError):
        OCRPipeline().extract("missing-file.png")


def test_unsupported_file_extension_raises_value_error(tmp_path) -> None:
    path = tmp_path / "document.txt"
    path.write_text("hello", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file type"):
        OCRPipeline().extract(path)
