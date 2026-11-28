"""Configuration for Radar — loaded from TOML, overridable by environment.

No secrets live here. All sources must be explicitly listed in the allowlist;
the agent will never fetch a URL that is not in this file.
"""
from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field


@dataclass
class Source:
    id: str
    name: str
    url: str
    kind: str = "text"
    keywords: dict = field(default_factory=dict)  # keyword -> weight
    min_score: int = 5
    verify_with: str | None = None  # id of a second source used to corroborate


@dataclass
class Config:
    interval_seconds: int = 300
    max_cycles: int = 0          # 0 = run until stopped / kill switch
    max_minutes: int = 0         # 0 = no time cap
    max_consecutive_failures: int = 5
    sources: list = field(default_factory=list)
    reports_dir: str = "reports"
    traces_dir: str = "traces"
    state_path: str = "state/state.json"
    mock: bool = False
    mock_fixtures: str = "fixtures/mock_sources.json"


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def load_config(path: str) -> Config:
    with open(path, "rb") as fh:
        raw = tomllib.load(fh)
    poll = raw.get("poll", {})
    cfg = Config(
        interval_seconds=int(poll.get("interval_seconds", 300)),
        max_cycles=int(poll.get("max_cycles", 0)),
        max_minutes=int(poll.get("max_minutes", 0)),
        max_consecutive_failures=int(poll.get("max_consecutive_failures", 5)),
        reports_dir=poll.get("reports_dir", "reports"),
        traces_dir=poll.get("traces_dir", "traces"),
        state_path=poll.get("state_path", "state/state.json"),
        mock_fixtures=poll.get("mock_fixtures", "fixtures/mock_sources.json"),
    )
    for s in raw.get("source", []):
        cfg.sources.append(
            Source(
                id=s["id"],
                name=s.get("name", s["id"]),
                url=s["url"],
                kind=s.get("kind", "text"),
                keywords=dict(s.get("keywords", {})),
                min_score=int(s.get("min_score", 5)),
                verify_with=s.get("verify_with"),
            )
        )
    return cfg


def apply_env_overrides(cfg: Config) -> Config:
    """Environment overrides (documented in .env.example). Never secrets."""
    if os.environ.get("RADAR_MOCK", "").lower() in ("1", "true", "yes"):
        cfg.mock = True
    cfg.interval_seconds = _env_int("RADAR_INTERVAL_SECONDS", cfg.interval_seconds)
    cfg.max_cycles = _env_int("RADAR_MAX_CYCLES", cfg.max_cycles)
    cfg.max_minutes = _env_int("RADAR_MAX_MINUTES", cfg.max_minutes)
    return cfg
