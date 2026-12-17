"""Matching on Unicode code points (Python str). Positions are CODE-POINT indices.

No normalisation or diacritic folding: strings match only if their code points are equal.
"""
from src.matching import ALGORITHMS


def to_text(value):
    """Strict decoding: malformed UTF-8 raises UnicodeDecodeError."""
    return value.decode("utf-8") if isinstance(value, bytes) else value


def find_all(text, patterns, algorithm="kmp"):
    matcher = ALGORITHMS[algorithm]([to_text(p) for p in patterns])
    return sorted(matcher.search(to_text(text)))
