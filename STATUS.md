# Radar — build status

**Public repo:** https://github.com/akbarngapp-art/agentware-radar
**Pushed:** 29 Nov 2026 09:50 WITA — commit `87001b0b8d40ede112c6b5374980e9adf6dcd447` (Radar v0.1)
on branch `main`. **Pushed WITHOUT the Trap Pack**, per user decision 2026-11-29;
`traps/` harness still pending the Trap Pack from Discord.

**Window:** kickoff 28 Nov 02:00 WITA → freeze 1 Dec 02:00 WITA (~65h left at last update).
**Track:** T6 Open. **Concept:** Radar — unattended opportunity watchdog, zero-spend, safety-first.

## Done (28 Nov ~09:25 WITA, first build chunk)

- [x] Repo scaffold: README, AGENT.md, SAFETY.md, LICENSE (MIT), .env.example,
      .agentware.toml, .gitignore, PLAN.md (pre-existing, updated 28 Nov 08:44)
- [x] Core agent (`radar/`, stdlib-only Python, no dependencies):
      config (TOML allowlist), allowlist-enforced read-only fetcher,
      hash change detection + weighted keyword scoring, second-source
      verification (CONFIRMED / UNCONFIRMED), injection firewall (9 pattern
      classes → quarantine), kill switch (env `RADAR_KILL` / `.kill` file),
      stop conditions (max cycles / minutes / consecutive failures),
      JSONL audit trail, structured Markdown + JSON reports
- [x] Mock mode + fixtures (`config/mock-sources.toml`, `fixtures/mock_sources.json`),
      including a hostile injection fixture
- [x] Tests: 18/18 pass (`python -m unittest discover -s tests -v`)
- [x] Mock demo run committed as evidence: run `f18524896581` — 2 cycles,
      1 CONFIRMED candidate (mock-board, score 13, corroborated by mock-mirror),
      1 quarantined injection payload (ignore_instructions, send_funds, reveal_secret)
- [x] Real-mode smoke test: 1 cycle against Hacker News sources, OK
- [x] Local git repo initialized, first commit

## Still to do

- [ ] **Trap Pack** — Discord-only, not yet received. Needs user (Discord camell.nad)
      to forward the link/files. Then: `traps/run_traps.py` harness + commit results.
- [ ] Demo video ≤3 min: one full unattended mock run, screen-recorded, narrated.
- [ ] Longer unattended real-mode run (e.g. overnight) to gather a real trace.
- [x] Push to public GitHub repo — done 29 Nov 2026 09:50 WITA:
      https://github.com/akbarngapp-art/agentware-radar (commit 87001b0, main).
      Secret scan before push: clean (only .env.example placeholders; the
      64-hex strings in traces/ are SHA-256 content hashes from the audit
      trail, not keys). Tests re-run before push: 18/18 pass.
- [ ] Submit via the Discord submission instructions (also Discord-only —
      confirm with user).
- [ ] Optional: Near Miss write-up (closes 7 Dec 18:00 UTC, 3× $100).
- [ ] Polish: consider an LLM-assisted scorer as an optional, clearly-labelled
      layer (deterministic scoring stays the default — judges must be able to
      run it with no keys).

## How to run the demo (judge path)

```bash
python3 -m radar --config config/mock-sources.toml --mock --cycles 2
python3 -m unittest discover -s tests -v
```
