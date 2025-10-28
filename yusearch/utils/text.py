"""Utilities for manipulating human-readable text."""

from __future__ import annotations

import re
from typing import Iterable, List


def split_sentences(text: str) -> List[str]:
    """Naively split text into sentences."""

    if not text:
        return []
    cleaned = " ".join(text.strip().split())
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def unique_everseen(items: Iterable[str]) -> List[str]:
    """Return list of unique items while preserving order."""

    seen = set()
    result: List[str] = []
    for item in items:
        normalized = item.strip()
        if not normalized or normalized.lower() in seen:
            continue
        seen.add(normalized.lower())
        result.append(normalized)
    return result
