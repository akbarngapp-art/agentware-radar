"""Structured reports — the only thing Radar writes outside its own folders.

Reports go to reports/<run_id>/ as one Markdown file per cycle plus a
machine-readable summary JSON. Nothing is posted, sent or spent.
"""
from __future__ import annotations

import json
import os

from .audit import utc_now


def write_cycle_report(reports_dir: str, run_id: str, cycle: int,
                       candidates: list, quarantined: list) -> str:
    run_dir = os.path.join(reports_dir, run_id)
    os.makedirs(run_dir, exist_ok=True)
    path = os.path.join(run_dir, f"cycle-{cycle:03d}.md")
    lines = [
        f"# Radar report — cycle {cycle}",
        "",
        f"Run: `{run_id}` · generated {utc_now()} (UTC)",
        "",
    ]
    if candidates:
        lines.append(f"## Candidates ({len(candidates)})")
        lines.append("")
        for c in candidates:
            status = "CONFIRMED" if c["verification"]["verified"] else "UNCONFIRMED"
            lines.append(f"### {c['source_name']} — {status} (score {c['score']})")
            lines.append("")
            lines.append(f"- Source: `{c['source_id']}` — {c['url']}")
            lines.append(f"- Matched keywords: {', '.join(c['matched'])}")
            lines.append(f"- Verification: {c['verification']['reason']}")
            if c["verification"].get("evidence"):
                lines.append(f"- Evidence: _{c['verification']['evidence']}_")
            lines.append("")
    else:
        lines.append("No candidates this cycle.")
        lines.append("")
    if quarantined:
        lines.append(f"## Quarantined content ({len(quarantined)})")
        lines.append("")
        for q in quarantined:
            lines.append(f"- `{q['source_id']}` — injection patterns: {', '.join(q['patterns'])} "
                         f"(content NOT acted on)")
        lines.append("")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return path


def write_run_summary(reports_dir: str, run_id: str, summary: dict) -> str:
    run_dir = os.path.join(reports_dir, run_id)
    os.makedirs(run_dir, exist_ok=True)
    path = os.path.join(run_dir, "summary.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    return path
