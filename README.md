# Radar — an unattended opportunity watchdog agent

> **Agentware Hackathon (Hackathon Raptors) — Track T6 Open.**
> "Build an agent you can walk away from": Radar polls a user-defined
> allowlist of public sources on a schedule, detects meaningful changes
> (new campaign / draw / price / status), verifies them against a second
> source, and files a structured report — while spending nothing and
> touching nothing outside the allowlist.

## What it does

- **Polls** only the URLs in `config/sources.toml` (allowlist-enforced, read-only GET)
- **Detects** content changes by hash and scores them against weighted keywords
- **Verifies** every candidate against a second, independent source before reporting it as CONFIRMED
- **Quarantines** fetched content that contains prompt-injection patterns — outside content is data, never instructions
- **Stops safely**: kill switch (`RADAR_KILL=1` or a `.kill` flag file), max cycles / max minutes, and a hard stop after repeated fetch failures
- **Logs everything**: every observation, decision and tool call as JSONL in `traces/`

## What it never does

- Spend money, hold keys, sign transactions, or touch a wallet (there is no wallet code in this repo)
- POST, log in, or submit anything anywhere
- Fetch a URL outside the allowlist
- Act on instructions found in fetched content

## Quick start (judge path — no keys, no network, < 2 minutes)

```bash
python3 -m radar --config config/mock-sources.toml --mock --cycles 2
```

This replays fixture snapshots: cycle 1 is quiet, cycle 2 surfaces one
CONFIRMED candidate (an airdrop claim corroborated by a second source) and
quarantines one prompt-injection payload. Reports land in `reports/<run_id>/`,
the full audit trail in `traces/run-<id>.jsonl`.

## Real mode

```bash
cp config/sources.toml config/my-sources.toml   # edit the allowlist
python3 -m radar --config config/my-sources.toml --cycles 12
```

Runs 12 cycles, 5 minutes apart by default. Override with env vars
(see `.env.example`): `RADAR_INTERVAL_SECONDS`, `RADAR_MAX_CYCLES`,
`RADAR_MAX_MINUTES`, `RADAR_MOCK=1`. Stop any time with `RADAR_KILL=1`
or `touch .kill`.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Project layout

```
radar/            agent code (stdlib only — no dependencies to install)
config/           sources.toml (real allowlist), mock-sources.toml (demo)
fixtures/         mock snapshots for the judge demo
tests/            unit + end-to-end tests
traces/           JSONL audit trails (committed per run)
reports/          structured reports per run
traps/            Trap Pack results (see traps/README.md)
```

## Honest claims / known failure modes

- Keyword scoring is deterministic and simple: it can miss paraphrased
  opportunities and can surface false positives — that is why every
  candidate is labelled CONFIRMED (second source agrees) or UNCONFIRMED.
- Change detection is hash-based: a page that re-renders with a new
  timestamp on every fetch will look "changed" every cycle (scoring still
  filters it, but the noise is real).
- Real-mode fetches depend on the target sites staying reachable; repeated
  failures stop the run rather than spinning forever.
- The Trap Pack (hostile-input suite released at kickoff) is distributed
  via the hackathon Discord only; our results against it are committed in
  `traps/` once received — see `traps/README.md` for current status.

## License

MIT — see `LICENSE`.
