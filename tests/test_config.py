import pytest

from ocr_pipeline import OCRConfig


def test_config_normalizes_provider() -> None:
    config = OCRConfig(provider=" TESSERACT ", languages=("eng",), dpi=300)

    assert config.provider == "tesseract"


def test_config_rejects_unknown_provider() -> None:
    with pytest.raises(ValueError, match="provider"):
        OCRConfig(provider="unknown")


def test_config_rejects_low_dpi() -> None:
    with pytest.raises(ValueError, match="dpi"):
        OCRConfig(dpi=50)
