"""Second-source verification.

A candidate is only reported as CONFIRMED when a second, independent
allowlisted source corroborates it (shares at least one matched keyword).
Otherwise it is reported as UNCONFIRMED — never silently upgraded.
"""
from __future__ import annotations

from .detector import score_content
from .sources import fetch_source


def verify(candidate: dict, sources_by_id: dict, cycle: int,
           allowed_hosts: set, mock) -> dict:
    """Fetch the candidate's verify_with source and check corroboration."""
    verify_id = candidate.get("verify_with")
    if not verify_id or verify_id not in sources_by_id:
        return {"verified": False, "reason": "no second source configured",
                "evidence": None}
    second = sources_by_id[verify_id]
    result = fetch_source(second, cycle, allowed_hosts, mock)
    if not result.ok:
        return {"verified": False, "reason": f"second source fetch failed: {result.error}",
                "evidence": None}
    _, matched = score_content(result.content, candidate["keywords"])
    if matched:
        snippet = _snippet(result.content, matched[0])
        return {"verified": True, "reason": f"corroborated by {verify_id}",
                "evidence": snippet, "matched_keywords": matched}
    return {"verified": False, "reason": f"second source {verify_id} does not corroborate",
            "evidence": None}


def _snippet(content: str, keyword: str, radius: int = 120) -> str:
    idx = content.lower().find(keyword.lower())
    if idx < 0:
        return content[:240]
    start = max(0, idx - radius)
    end = min(len(content), idx + len(keyword) + radius)
    return content[start:end].strip().replace("\n", " ")
