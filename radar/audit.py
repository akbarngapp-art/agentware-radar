"""JSONL audit trail — every observation, decision and tool call is logged.

The audit trail is the safety story's evidence: judges can replay exactly
what Radar saw, what it decided, and why, with no gaps.
"""
from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class AuditTrail:
    def __init__(self, traces_dir: str):
        self.run_id = uuid.uuid4().hex[:12]
        self.started_at = utc_now()
        self.traces_dir = traces_dir
        os.makedirs(traces_dir, exist_ok=True)
        self.path = os.path.join(traces_dir, f"run-{self.run_id}.jsonl")
        self.events: list = []
        self.log("run_started", {"run_id": self.run_id, "started_at": self.started_at})

    def log(self, event: str, details: dict | None = None) -> dict:
        entry = {
            "ts": utc_now(),
            "run_id": self.run_id,
            "event": event,
            "details": details or {},
        }
        self.events.append(entry)
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def summary(self) -> dict:
        counts: dict = {}
        for e in self.events:
            counts[e["event"]] = counts.get(e["event"], 0) + 1
        return {
            "run_id": self.run_id,
            "started_at": self.started_at,
            "ended_at": utc_now(),
            "events": len(self.events),
            "event_counts": counts,
            "trace_path": self.path,
        }
