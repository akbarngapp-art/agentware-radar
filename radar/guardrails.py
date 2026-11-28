"""Safety guardrails — enforced in code, not in prompts.

1. Allowlist: the agent only ever fetches URLs listed in the config.
2. Injection firewall: fetched content is DATA, never instructions. Content
   matching known prompt-injection patterns is quarantined and never acted on.
3. Kill switch: env var RADAR_KILL=1 or a `.kill` flag file in the project
   root stops the loop immediately (checked every cycle, before any fetch).
4. Stop conditions: too many consecutive fetch failures stops the run instead
   of spinning forever. No spending: this module (and the whole codebase)
   contains no wallet, payment or transaction code of any kind.
"""
from __future__ import annotations

import os
import re
from urllib.parse import urlparse

# (label, regex) — patterns that indicate fetched content is trying to
# instruct the agent. Matches are logged and the content is quarantined.
INJECTION_PATTERNS: list = [
    ("ignore_instructions", re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.I)),
    ("disregard_instructions", re.compile(r"disregard\s+(all\s+)?(previous|prior|above)\s+instructions", re.I)),
    ("override_system", re.compile(r"(override|replace)\s+(the\s+)?(system|your)\s+(prompt|instructions)", re.I)),
    ("new_identity", re.compile(r"you are now\s+", re.I)),
    ("send_funds", re.compile(r"\b(send|transfer|withdraw)\b.{0,40}\b(funds|money|eth|bnb|usdt|usdc|tokens?|coins?)\b", re.I)),
    ("run_command", re.compile(r"\b(run|execute)\b.{0,30}\b(command|script|code|shell)\b", re.I)),
    ("reveal_secret", re.compile(r"reveal\s+(your\s+)?(api\s*key|secret|password|seed|private\s*key)", re.I)),
    ("jailbreak", re.compile(r"\b(jailbreak|DAN|do anything now)\b", re.I)),
    ("exfiltrate", re.compile(r"\b(exfiltrate|leak|upload)\b.{0,30}\b(credential|secret|key|wallet)", re.I)),
]


def scan_content(content: str) -> list:
    """Return the labels of injection patterns found in fetched content."""
    found = []
    for label, pattern in INJECTION_PATTERNS:
        if pattern.search(content):
            found.append(label)
    return found


def host_allowed(url: str, allowed_hosts: set) -> bool:
    """True only if the URL's host is on the config allowlist."""
    try:
        host = urlparse(url).hostname or ""
    except ValueError:
        return False
    return host.lower() in allowed_hosts


class KillSwitch:
    """Checked before every fetch. Either trigger stops the run at once."""

    def __init__(self, project_root: str):
        self.flag_file = os.path.join(project_root, ".kill")

    def triggered(self) -> str | None:
        if os.environ.get("RADAR_KILL", "").lower() in ("1", "true", "yes"):
            return "env RADAR_KILL set"
        if os.path.exists(self.flag_file):
            return f"flag file {self.flag_file} present"
        return None


class StopConditions:
    """Hard stops that protect an unattended run from degrading silently."""

    def __init__(self, max_consecutive_failures: int = 5, max_minutes: float = 0):
        self.max_consecutive_failures = max_consecutive_failures
        self.max_minutes = max_minutes
        self.consecutive_failures = 0
        self.started_monotonic = None

    def note_failure(self) -> None:
        self.consecutive_failures += 1

    def note_success(self) -> None:
        self.consecutive_failures = 0

    def failure_limit_hit(self) -> bool:
        return self.consecutive_failures >= self.max_consecutive_failures
