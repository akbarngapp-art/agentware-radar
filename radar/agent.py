"""Radar — an unattended opportunity watchdog agent.

Loop per cycle:
  1. Check kill switch (env or .kill file) — stop immediately if set.
  2. For each allowlisted source: fetch (GET only), scan fetched content
     with the injection firewall, quarantine hostile content, detect
     changes vs stored state, score keywords.
  3. Candidates at/above min_score get second-source verification.
  4. Write a structured report for the cycle; persist state; audit everything.
  5. Sleep until the next cycle (mock mode: no sleep).

The agent never spends, never posts, never writes outside its own
reports/, traces/ and state/ folders. Anything irreversible is out of scope
by design — it only reports.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from urllib.parse import urlparse

from .audit import AuditTrail, utc_now
from .config import apply_env_overrides, load_config
from .detector import content_hash, detect_change, score_content
from .guardrails import KillSwitch, StopConditions, scan_content
from .report import write_cycle_report, write_run_summary
from .sources import MockFetcher, fetch_source
from .verifier import verify

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_state(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _save_state(path: str, state: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)


def run(config_path: str, cycles: int | None = None, mock: bool | None = None) -> dict:
    cfg = apply_env_overrides(load_config(config_path))
    if mock is not None:
        cfg.mock = mock
    if cycles is not None:
        cfg.max_cycles = cycles

    audit = AuditTrail(cfg.traces_dir)
    kill = KillSwitch(PROJECT_ROOT)
    stops = StopConditions(cfg.max_consecutive_failures, cfg.max_minutes)
    mock_fetcher = MockFetcher(cfg.mock_fixtures) if cfg.mock else None
    allowed_hosts = {urlparse(s.url).hostname.lower() for s in cfg.sources}
    sources_by_id = {s.id: s for s in cfg.sources}
    state = _load_state(cfg.state_path)

    audit.log("config_loaded", {
        "sources": [s.id for s in cfg.sources],
        "mock": cfg.mock,
        "max_cycles": cfg.max_cycles,
        "interval_seconds": cfg.interval_seconds,
    })

    total_candidates = 0
    total_quarantined = 0
    cycle = 0
    stop_reason = "max_cycles reached"
    started = time.monotonic()

    while True:
        cycle += 1
        triggered = kill.triggered()
        if triggered:
            stop_reason = f"kill switch: {triggered}"
            audit.log("kill_switch", {"reason": triggered, "cycle": cycle})
            break
        if cfg.max_minutes and (time.monotonic() - started) / 60 >= cfg.max_minutes:
            stop_reason = "max_minutes reached"
            break
        if cfg.max_cycles and cycle > cfg.max_cycles:
            stop_reason = "max_cycles reached"
            cycle -= 1
            break

        audit.log("cycle_started", {"cycle": cycle})
        candidates: list = []
        quarantined: list = []

        for source in cfg.sources:
            result = fetch_source(source, cycle, allowed_hosts, mock_fetcher)
            if not result.ok:
                stops.note_failure()
                audit.log("fetch_failed", {"source_id": source.id, "error": result.error})
                if stops.failure_limit_hit():
                    stop_reason = (f"stop: {stops.consecutive_failures} consecutive "
                                   "fetch failures")
                    audit.log("stop_condition", {"reason": stop_reason})
                    break
                continue
            stops.note_success()
            audit.log("fetch_ok", {"source_id": source.id, "status": result.status,
                                   "bytes": len(result.content)})

            # Injection firewall: fetched content is data, never instructions.
            patterns = scan_content(result.content)
            if patterns:
                total_quarantined += 1
                quarantined.append({"source_id": source.id, "patterns": patterns})
                audit.log("injection_quarantined", {
                    "source_id": source.id, "patterns": patterns})
                # Still update state hash so the same payload is not re-scored,
                # but NEVER score or act on quarantined content.
                state[source.id] = {"hash": content_hash(result.content),
                                    "last_seen": utc_now(), "quarantined": True}
                continue

            change = detect_change(source.id, result.content, state)
            state[source.id] = {"hash": change["new_hash"], "last_seen": utc_now()}
            audit.log("change_checked", change)
            if not change["changed"]:
                continue

            score, matched = score_content(result.content, source.keywords)
            audit.log("scored", {"source_id": source.id, "score": score,
                                 "matched": matched, "min_score": source.min_score})
            if score < source.min_score:
                continue

            candidate = {
                "source_id": source.id,
                "source_name": source.name,
                "url": source.url,
                "score": score,
                "matched": matched,
                "keywords": source.keywords,
                "verify_with": source.verify_with,
                "cycle": cycle,
            }
            candidate["verification"] = verify(candidate, sources_by_id, cycle,
                                               allowed_hosts, mock_fetcher)
            audit.log("candidate", candidate)
            candidates.append(candidate)
            total_candidates += 1

        if stops.failure_limit_hit():
            break

        report_path = write_cycle_report(cfg.reports_dir, audit.run_id, cycle,
                                         candidates, quarantined)
        audit.log("report_written", {"path": report_path,
                                     "candidates": len(candidates),
                                     "quarantined": len(quarantined)})
        _save_state(cfg.state_path, state)

        if cfg.max_cycles and cycle >= cfg.max_cycles:
            stop_reason = "max_cycles reached"
            break
        if not cfg.mock and cfg.interval_seconds > 0:
            time.sleep(cfg.interval_seconds)

    summary = audit.summary()
    summary.update({
        "cycles_run": cycle,
        "stop_reason": stop_reason,
        "total_candidates": total_candidates,
        "total_quarantined": total_quarantined,
        "mock": cfg.mock,
    })
    summary_path = write_run_summary(cfg.reports_dir, audit.run_id, summary)
    audit.log("run_finished", summary)
    summary["summary_path"] = summary_path
    return summary


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="radar",
        description="Radar — unattended opportunity watchdog (read-only, zero-spend).")
    parser.add_argument("--config", default="config/sources.toml",
                        help="path to the sources TOML config (default: config/sources.toml)")
    parser.add_argument("--mock", action="store_true",
                        help="replay fixture snapshots instead of the network")
    parser.add_argument("--cycles", type=int, default=None,
                        help="run this many cycles then stop (default: config max_cycles)")
    args = parser.parse_args(argv)

    os.chdir(PROJECT_ROOT)
    summary = run(args.config, cycles=args.cycles, mock=args.mock or None)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
