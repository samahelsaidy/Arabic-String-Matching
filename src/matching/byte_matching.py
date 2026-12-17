"""Matching on raw UTF-8 bytes. Positions are BYTE offsets."""
from src.matching import ALGORITHMS


def to_bytes(value):
    return value if isinstance(value, bytes) else value.encode("utf-8")


def find_all(text, patterns, algorithm="kmp"):
    matcher = ALGORITHMS[algorithm]([to_bytes(p) for p in patterns])
    return sorted(matcher.search(to_bytes(text)))


def byte_to_codepoint_offsets(data):
    """Map each character-boundary byte offset to its code-point index."""
    table, offset = {}, 0
    for index, char in enumerate(data.decode("utf-8")):
        table[offset] = index
        offset += len(char.encode("utf-8"))
    return table
