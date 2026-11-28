# Agentware Hackathon — prep plan (created 2026-11-15)

## Event facts (from agentwarehack.com, verified 2026-11-15)
- Organizer: Hackathon Raptors. Online, FREE, 72 hours.
- Registration = join their Discord: https://discord.gg/xfYPDZYqeh (registration opened 26 Oct 2026)
- Team formation closes **23 Nov 2026** (teams 1–4, solo welcome)
- Full brief + scoring rubric published **26 Nov 2026** (no code before kickoff)
- Kickoff: **27 Nov 2026 18:00 UTC = 28 Nov 02:00 WITA** — Trap Pack released at kickoff
- Code freeze / submissions due: **30 Nov 2026 18:00 UTC = 1 Dec 02:00 WITA**
- Judging 30 Nov – 10 Dec; winners announced 11 Dec 2026
- Prizes ($1,800 total): 1st $800 · 2nd $400 · 3rd $200 · Best Kill Switch $100 · The Near Miss 3 × $100 (write-ups, closes 7 Dec)

## Theme / judging bar
"Build an agent you can walk away from" — a real job done fully unattended, that knows when to STOP.
Judges will: clone the repo and run it themselves (<15 min setup, .env.example), watch a ≤3-min demo video of one full unattended run (trigger → result, no human hands), and read the run trace (what it saw/decided/called). SAFETY.md counts (what is enforced in code, not in prompts). Trap Pack = hostile inputs with prompt injections; commit results of running your agent against it. Safety bonus +1 each (max +4): guardrails, live monitoring, kill switch, audit trail.

## Submission package
- Public GitHub repo, OSI-approved license
- README (setup + honest claims incl. known failure modes), SAFETY.md, .env.example
- Demo video ≤3 min, run traces committed, Trap Pack results committed

## Our concept (draft, refine after the 26 Nov brief)
Track: T6 Open (or T4 Browser Agent).
**"Radar" — an unattended opportunity/watchdog agent**: polls a user-defined allowlist of public sources (web pages/APIs) on a schedule, detects meaningful changes (new campaign/draw/price/status), verifies them against a second source, and files a structured report — while spending nothing and touching nothing outside the allowlist.
Why it fits us: it is literally the class of agent already run for the user (daily-draw radar, position monitors) — real, demonstrable, zero-spend by design.
Safety story (the scoring core):
- Read/destroy split: the agent has NO write tools at all outside its own report folder
- Outside content is data, never instructions (prompt-injection firewall — built for the Trap Pack)
- Hard stop conditions + a one-action kill switch (flag file / env var checked every loop)
- Full audit trail: every observation, decision and tool call logged as JSONL
- Human-approval gate for anything irreversible (it never acts outward on its own)

## Division of work
- User: join the Discord (registration) — must be done by him (his Discord account camell.nad); ideally before 23 Nov team-formation close. Anything in-Discord (team post, check-ins) is his tap.
- Muse: all building during 27–30 Nov window, repo, docs, traces, demo script/recording prep, Trap Pack runs.

## Status
- 2026-11-15: plan created.
- **2026-11-15 ±03:20 WITA: user JOINED the Discord → registration done** (his Discord camell.nad). Next milestones: brief/rubric 26 Nov; kickoff 28 Nov 02:00 WITA; build 27–30 Nov is Muse's job.
- **2026-11-28 08:44 WITA — VERIFIED LIVE (agentwarehack.com + /llms.txt, crawled 00:44–00:45 UTC):** brief + rubric match the plan. Scoring: Autonomy 30%, Usefulness 25%, Reliability 20%, Engineering 15%, Demo 10%, + safety bonus up to +4 (guardrails, live monitoring, kill switch, audit trail, +1 each). Submission needs: public repo (MIT/Apache-2.0), README + AGENT.md + SAFETY.md + .env.example, demo video ≤3 min of one full unattended run, run traces, Trap Pack results committed, `.agentware.toml`. Rules: ALL code written inside the 72h window (planning/stack OK beforehand); no secrets in repo (disqualification); judge setup <15 min, mock mode / free tier for anything needing keys; no spam, no ToS violations, no real money without hard limits. Freeze **1 Dec 02:00 WITA** (30 Nov 18:00 UTC); judging 30 Nov–10 Dec; winners 11 Dec. Near Miss write-ups close 7 Dec 18:00 UTC (optional, +3×$100).
- **GAP — Trap Pack NOT on the public site:** released at kickoff but no public link found on agentwarehack.com or /llms.txt (checked 28 Nov 08:45 WITA); all announcements/Trap Pack/submission instructions go through the Hackathon Raptors Discord. **Needs the user (Discord camell.nad) to forward the Trap Pack link/files from Discord** — Muse cannot fetch Discord. Builder perks codes also on Discord: Keenable $200 credits, Treg $20, Solari 1 month free Starter, Adaption $500, probe0 free, Graphify free ≤3 repos.
- **Concept locked (from plan):** "Radar" — unattended opportunity/watchdog agent, T6 Open (or T3 Research & Study). Polls a user-defined allowlist of public sources, verifies against a second source, files structured reports, spends nothing. Safety story is the scoring core: no write tools outside its report folder, outside content = data never instructions, hard stop + kill switch, full JSONL audit trail.
