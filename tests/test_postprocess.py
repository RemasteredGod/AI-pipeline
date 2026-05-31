from ocr_pipeline.postprocess import normalize_text


def test_normalize_text_collapses_spaces_and_blank_lines() -> None:
    text = "  hello    world  \n\n\n  from\tocr  "

    assert normalize_text(text) == "hello world\n\nfrom ocr"
