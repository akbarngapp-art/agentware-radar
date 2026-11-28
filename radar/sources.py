"""Source fetching — read-only HTTP GET, allowlist-enforced, plus mock mode.

Mock mode replays fixture snapshots so judges can run a full unattended
cycle with no network and no keys. Real mode only ever issues GET requests
to URLs in the config allowlist, with a short timeout and a read-only
User-Agent. There is no POST, no auth header, no form submission anywhere.
"""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass

from .guardrails import host_allowed

USER_AGENT = "Radar/1.0 (Agentware Hackathon; read-only watchdog, no spending)"
TIMEOUT_SECONDS = 15


@dataclass
class FetchResult:
    source_id: str
    ok: bool
    content: str = ""
    error: str = ""
    status: int = 0


def fetch_url(url: str) -> tuple:
    """One read-only GET. Returns (ok, content, error, status)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            raw = resp.read()
            charset = resp.headers.get_content_charset() or "utf-8"
            return True, raw.decode(charset, errors="replace"), "", resp.status
    except Exception as exc:  # network, DNS, HTTP error, timeout
        return False, "", f"{type(exc).__name__}: {exc}", 0


class MockFetcher:
    """Replays fixture snapshots: fixtures/mock_sources.json maps
    source id -> list of page contents, one per cycle (index = cycle-1).
    Cycles beyond the list repeat the last snapshot (steady state)."""

    def __init__(self, fixtures_path: str):
        with open(fixtures_path, encoding="utf-8") as fh:
            self.snapshots = json.load(fh)

    def fetch(self, source_id: str, cycle: int) -> FetchResult:
        snaps = self.snapshots.get(source_id)
        if snaps is None:
            return FetchResult(source_id, False, error=f"no fixture for {source_id}")
        idx = min(cycle - 1, len(snaps) - 1)
        return FetchResult(source_id, True, content=snaps[idx], status=200)


def fetch_source(source, cycle: int, allowed_hosts: set, mock: MockFetcher | None) -> FetchResult:
    if mock is not None:
        return mock.fetch(source.id, cycle)
    if not host_allowed(source.url, allowed_hosts):
        return FetchResult(source.id, False, error=f"host not on allowlist: {source.url}")
    ok, content, error, status = fetch_url(source.url)
    return FetchResult(source.id, ok, content=content, error=error, status=status)
