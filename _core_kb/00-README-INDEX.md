# Sports Betting Knowledge Base — Index

A portable knowledge base for researching sports bets with an LLM. Upload `_core_kb/` plus the
engine folder for the sport you are running to an LLM project's knowledge, paste the instruction
block from KBA 11 into the project's custom instructions, and the assistant has the workflow, the
tools and the guardrails it needs to do the work with its own reasoning, web access, and code sandbox.

## Project instructions

The canonical, paste-ready instructions live in
[KBA 11 §2 — Custom instructions](11-llm-operating-guide.md#2-custom-instructions-paste-this-in).
Use that block for an LLM project, or direct a folder-aware agent to read it before working.
It covers task routing, source freshness, the performance-vs-line workflow, context and game
plan, parlays, profile maintenance, and answer format.

**The approach (effective 2026-12-14):** bets are found and judged by performance against the
line, not by expected value. For each candidate: recent form (last 5, last 10, season, current
role); similar situations (vs this opponent, prime time, home/away, division, rest, game script,
same QB, with/without teammates, similar defenses); where those averages, medians and over/under
counts sit against the line; then the game plan and context that say whether it should repeat.
EV, devigging and model BET/PASS labels are optional price math, used only when the user asks.
"Track A" (NFL) and "Track B" (NBA) in older files now share this workflow.

## Layout

For freshness, start with the repository-root [MANIFEST.md](../MANIFEST.md),
[NFL CURRENT.md](../nfl_prediction_engine/team_profiles/2026/CURRENT.md), or the NBA season's
`MANIFEST.md`. These separate modification times from the evidence windows inside the files.
See [KBA 12 — File Freshness and Project Access](12-file-freshness-and-project-access.md)
for scope, regeneration and cross-platform session rules.

| Folder | Contents |
|---|---|
| `_core_kb/` | Sport-agnostic shared files: market reference, form and splits, context, guardrails, staking, checklist, data sources, operating guide and freshness/access (KBA 00–03, 07–12) |
| `shared/` | Tools both sports use: `PROP-RESEARCH.md` and `prop_research.py` (performance-vs-line tables), the optional price tools `track_a_evaluator.py` and `sim_toolkit.py`, their tests and a fictional example board |
| `nfl_prediction_engine/` | NFL only: `nfl_game_logs.py` (game logs with situational tags), nflverse captures, KBA 05–06, statistical foundations, team ratings and the `sports_sim/` package, NFL models, tests, profile tooling and 32 team profiles |
| `nba_reasoning_engine/` | NBA only: the operating guide (`NBA-OPERATING-GUIDE.md`), the data update (`update_nba_data.py`), `nba_game_logs.py` (game logs with situational tags, same format as the NFL builder), NBA qualitative metrics, and team profiles in `team_profiles/<season>/` |
| `_archive/` | Superseded material kept for reference, including the model-value (EV) era guidance in `model-value-2026-12-14/` |

The knowledge lives in these files. Research can run on demand using the local game-log
builders and shared tools; the Windows deployment also has scheduled data refresh, prediction
and grading workers, a git-synced private suggestion ledger, and generated Picks and Prop Lab
dashboards (see [dashboard guide](../shared/DASHBOARD.md) and [Prop Lab](../shared/PROP-LAB.md)).
The scheduled workers and dashboards are not required to read the reusable guidance.

---

## One workflow, two lenses

Both sports run the same workflow; they differ in the data and the context that matter.

1. **Performance vs the line (the numbers):** recent form and situational splits against the
   current line, computed from tagged game logs (`nfl_game_logs.py` for NFL, `nba_game_logs.py`
   for NBA) with the shared, sport-agnostic `shared/prop_research.py`. See KBA 02, KBA 09 and
   `shared/PROP-RESEARCH.md`.
2. **Context and game plan (the story):** scheme, coaching tendencies, injuries and usage
   redistribution, expected script, weather, rest. Relies on KBA 03, 07 and the team profiles.
   The output says whether this game should look like the supporting numbers, the strongest
   counterargument, and what would change the view.

---

## Files

| File | Covers | Read when |
|---|---|---|
| **01 — Edge and Market Framework** | Odds conversion, vig, devigging, EV, closing line value, market efficiency | Optional price math, only when the user asks; odds conversion and hold are handy reference |
| **02 — Form, Recency, and Situational Splits** | Reading recent form and situational splits against the line: windows, medians vs averages, small samples, role changes, contaminated splits, stabilization reference | Every prop or form-based read |
| **03 — Injury, Lineup, and Situational Context** | Injury impact by position and sport, usage redistribution, rest and travel, weather, officiating, home advantage, prime-time and motivation claims | Before every bet |
| **`nfl_prediction_engine/nfl_statistical_foundations.md`** (was 04) | Which football metrics predict, which mislead, and the inputs the NFL simulation needs | Gathering NFL inputs |
| **`nba_reasoning_engine/nba_qualitative_metrics.md`** (was 04) | Reading NBA stats as evidence of tactical identity, without projecting scores | Building an NBA profile or Matchup Thesis |
| **05 — Simulation and Calibration Toolkit** | Empirical variance tables, Normal/Poisson/Dixon-Coles/Monte Carlo methods, prop distributions, correlation and parlays, Kelly, calibration | Optional: only when the user asks for probabilities or price math |
| **06 — Per-Sport, Per-Prop Evaluation** | The general prop recipe, then per-sport tables covering every common prop: drivers, context checks, traps | Reading a specific prop's drivers and context |
| **07 — Reasoning Discipline and Guardrails** | Anti-hallucination rules, narrative vs evidence, human biases, the pass test, red flags | Every analysis; the assistant should re-read this each time |
| **08 — Staking and Bankroll** | Flat units, variance expectations, operating rules, entertainment-budget framing; Kelly reference | Deciding how much |
| **09 — Pre-Bet Checklist** | Performance vs the line, situational splits, context, the call, execution checks | Evaluating a candidate and before placing anything |
| **10 — Data Sources** | Where every input actually lives, by sport, including game logs and splits, plus retrieval discipline | Looking things up |
| **11 — LLM Operating Guide** | Project setup, paste-ready custom instructions, prompt templates, when to force code execution, failure modes | Setting this up, and when output quality drifts |
| **12 — File Freshness and Project Access** | File inventories, source windows, snapshot consistency, updater publication and cross-platform access | Session freshness checks and profile updates |
| **`nfl_prediction_engine/nfl_game_logs.py`** | Builds per-player NFL game logs from nflverse play-by-play and schedule files, tagged with opponent, venue, prime time, slot, division, spread, QB, rest and weather for situational splits | Before NFL prop research |
| **`nba_reasoning_engine/nba_game_logs.py`** | The NBA counterpart: per-player game logs from the updater's data, tagged with opponent, venue, rest and back-to-back, national TV and with/without teammates | Before NBA prop research |
| **`shared/prop_research.py`** and **`shared/PROP-RESEARCH.md`** | Performance-vs-line tables for either sport: recent windows, current role, situational splits, thresholds, opportunity, projection, prices and the analyst's call; retains every candidate | Prop research and picks, both sports |
| **`shared/sim_toolkit.py`** | Reference implementation of KBA 05; 50-check self-test via `python sim_toolkit.py` | Optional price math; also imported by the research tool |
| **`shared/track_a_evaluator.py`** | Optional model-value check (BET / PASS / DIAGNOSTIC / ERROR) for when the user asks for EV, either sport (the name is a legacy label) | Only on request |
| **`nfl_prediction_engine/team_profiles/`** | 32 active NFL team tactical/metric profiles (`2026/`), archives, and instructional standard (`INSTRUCTIONAL-GUIDE.md`) | Before analyzing or pricing any NFL matchup |
| **`nba_reasoning_engine/NBA-OPERATING-GUIDE.md`** | How any agent handles "update team profiles", matchup analysis, and "best N bets today" | Every NBA request |
| **`nba_reasoning_engine/team_profiles/<season>/`** | Per team: written identity (`<team>.md`) and generated numbers (`data/<team>.md`); plus `schedule.md`, `CHANGES.md`, archives | Before any NBA analysis |

---

## Reading order

**First time:** 11 → 09 → 02 → 07. Those four are the spine: how to drive it, the checklist, how
to read form and splits against the line, and the guardrails.

**Per bet:** 09 (checklist) → whichever of 02, 03, 04, 06 the bet needs.

**Occasionally:** 08, 10 as reference; 01 and 05 only when the user asks for price math.

---

## Number confidence convention

Used throughout so you know which figures to trust and which to verify:

- `[firm]` — mathematically exact, or verified by execution. Safe to rely on.
- `[approx]` — reasonable rule of thumb. A starting prior; replace with real data when available.
- `[drifts]` — era- or league-dependent. Verify against a current source before use.

---

## What was verified rather than asserted

The quantitative claims in KBA 05 and KBA 08 (optional price-math reference) were executed, not
recalled. Notably:

- Power devigging shifts probability **toward the favorite** relative to the multiplicative method
  (this is commonly stated backwards).
- A naive independent possession-level simulation produces an NBA margin standard deviation of
  **16.5 against an empirical 11.5** — 43% too wide — because it ignores the positive correlation
  between the two teams' scores. Uncalibrated, this misprices a typical spread by 2.4 percentage
  points.
- **Full Kelly turns negative** with only a 2-point probability overestimate, while quarter Kelly
  stays positive. Betting 2× Kelly produces zero growth even with a real 55% edge.
- A 4% edge bettor over 1,000 bets sees a **median worst drawdown of 22.8 units** and finishes in
  the red 8.4% of the time. A break-even bettor finishes ahead about half the time.
- Proving a 2% edge to 95% confidence takes roughly **2,400 bets**.

---

## The honest framing

This knowledge base makes analysis better informed and better disciplined: every pick shows how
the player or team has actually done against the line, recently and in similar spots, and why the
game plan should or should not repeat it. It does not constitute a validated edge. Past production
does not guarantee the next game, situational samples are small, and books set lines with much of
the same information. Show the numbers honestly, keep the strongest counterargument visible, log
picks, and treat passing as a normal answer.
