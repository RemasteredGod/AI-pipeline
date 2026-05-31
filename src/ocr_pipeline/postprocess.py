"""Text cleanup helpers."""

import re

_MULTIPLE_SPACES = re.compile(r"[ \t]+")
_MULTIPLE_BLANK_LINES = re.compile(r"\n{3,}")


def normalize_text(text: str) -> str:
    """Normalize whitespace while preserving paragraph and page breaks."""

    normalized_lines = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        normalized_lines.append(_MULTIPLE_SPACES.sub(" ", line).strip())
    normalized = "\n".join(normalized_lines).strip()
    return _MULTIPLE_BLANK_LINES.sub("\n\n", normalized)
