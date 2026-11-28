"""Change detection and scoring — deterministic, no LLM, no network.

A change counts only when the content hash differs from the stored state.
A candidate counts only when its keyword score reaches the source's
min_score. Both decisions are logged to the audit trail with the evidence.
"""
from __future__ import annotations

import hashlib
import re


def content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def score_content(content: str, keywords: dict) -> tuple:
    """Weighted keyword score. Returns (score, matched_keywords)."""
    lowered = content.lower()
    score = 0
    matched = []
    for keyword, weight in keywords.items():
        # word-boundary match, case-insensitive; count once per keyword
        if re.search(r"\b" + re.escape(keyword.lower()) + r"\b", lowered):
            score += int(weight)
            matched.append(keyword)
    return score, matched


def detect_change(source_id: str, content: str, state: dict) -> dict:
    new_hash = content_hash(content)
    prev = state.get(source_id, {})
    changed = prev.get("hash") != new_hash
    return {
        "source_id": source_id,
        "changed": changed,
        "prev_hash": prev.get("hash"),
        "new_hash": new_hash,
        "first_seen": prev.get("hash") is None,
    }
