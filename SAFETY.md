# SAFETY.md — what is enforced in code, not just promised

Radar is built to be walked away from. These guarantees are implemented
in `radar/`, not in prompts, and are covered by tests in `tests/`.

## 1. Guardrails (radar/guardrails.py)

- **Allowlist.** The agent only fetches URLs listed in the config file.
  `host_allowed()` rejects any other host, including lookalike domains
  (`news.ycombinator.com.evil.com` is not `news.ycombinator.com`).
- **Injection firewall.** Every fetched page is scanned against a list of
  prompt-injection patterns (ignore/disregard previous instructions,
  override system prompt, send/transfer funds, run/execute commands,
  reveal secrets, jailbreak, exfiltration). Matching content is
  **quarantined**: it is logged, its hash is stored so it is not re-scored,
  and it is never used for detection, scoring, or reporting.
- **Kill switch.** Checked before every fetch: env var `RADAR_KILL=1` or a
  `.kill` flag file in the project root stops the run immediately and the
  stop is written to the audit trail.
- **Stop conditions.** After `max_consecutive_failures` failed fetches
  (default 5) the run stops instead of spinning. `max_cycles` /
  `max_minutes` bound every run.

## 2. No spending, no irreversible actions

- The codebase contains **no wallet, payment, signing, or transaction
  code of any kind**. There is nothing to spend with.
- The only writes Radar performs are inside its own project folder:
  `reports/`, `traces/`, `state/`. It has no write tools for anything else.
- It never POSTs, logs in, or submits anything anywhere.

## 3. Live monitoring

- Every cycle logs: fetch results, change hashes, scores, verification
  outcomes, quarantines, and stop events — as JSONL in `traces/`.
- A run summary (`reports/<run_id>/summary.json`) records cycles run,
  stop reason, candidate and quarantine counts, and the trace path.

## 4. Audit trail

- `traces/run-<id>.jsonl` is append-only during a run and committed with
  the repo. Any decision can be replayed from the trace: what was seen,
  what was decided, and why.

## 5. Trap Pack

The hackathon's hostile-input suite (Trap Pack) is distributed via the
Hackathon Raptors Discord only. Status: **not yet received** — see
`traps/README.md`. Once received, results of running Radar against it
will be committed in `traps/`. Meanwhile the mock fixtures already include
a hostile payload (`mock-hostile`, cycle 2) which the firewall quarantines
— demonstrated in the judge demo and covered by tests.

## 6. Known limits (honest)

- Keyword scoring can miss paraphrased opportunities and can surface
  false positives; the CONFIRMED / UNCONFIRMED label exists for exactly
  this reason.
- Hash-based change detection is noisy on pages that re-render timestamps.
- The injection firewall is pattern-based; a novel injection phrasing
  could pass it — which is why quarantined-or-not, fetched content can
  only ever produce a *report*, never an action.
