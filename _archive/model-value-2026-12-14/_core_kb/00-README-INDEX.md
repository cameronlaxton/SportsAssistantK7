# Sports Betting Knowledge Base — Index

A portable knowledge base for evaluating sports bets with an LLM. Upload `_core_kb/` plus the
engine folder for the track you are running to an LLM project's knowledge, paste the instruction
block from KBA 11 into the project's custom instructions, and the assistant has the framework, the
math, and the guardrails it needs to do the work with its own reasoning, web access, and code sandbox.

## Project instructions

The canonical, paste-ready instructions live in
[KBA 11 §2 — Custom instructions](11-llm-operating-guide.md#2-custom-instructions-paste-this-in).
Use that block for an LLM project, or direct a folder-aware agent to read it before working.
It covers task routing, source freshness, code-generated numbers, NFL quantitative checks,
NBA conditional recommendations, parlays, profile maintenance, and answer format.

Track A starts with research and independent analyst recommendations; its numerical checks gate
only the model-qualified BET label. A model PASS never suppresses the analyst's candidate or opinion.
Track B uses matchup reasoning with computed prop
numbers as support. Where general guidance conflicts, the NBA-specific rules in KBA 09 Track B
and the NBA operating guide govern NBA conditional recommendations and script-generated numbers;
KBA 11 makes that precedence explicit.

## Layout

For freshness, start with the repository-root [MANIFEST.md](../MANIFEST.md),
[NFL CURRENT.md](../nfl_prediction_engine/team_profiles/2026/CURRENT.md), or the NBA season's
`MANIFEST.md`. These separate modification times from the evidence windows inside the files.
See [KBA 12 — File Freshness and Project Access](12-file-freshness-and-project-access.md)
for scope, regeneration and cross-platform session rules.

| Folder | Contents |
|---|---|
| `_core_kb/` | Sport-agnostic shared files: market framework, form, context, guardrails, staking, checklist, data sources, operating guide and freshness/access (KBA 00–03, 07–12) |
| `nfl_prediction_engine/` | Track A, research-first with quantitative value checks: `prop_research.py`, `NFL-PROP-RESEARCH.md`, KBA 05–06, statistical foundations, `sim_toolkit.py`, `sports_sim/`, `track_a_evaluator.py`, tests, profile tooling and 32 team profiles |
| `nba_reasoning_engine/` | Track B, scheme-first NBA: the operating guide (`NBA-OPERATING-GUIDE.md`), the data update (`update_nba_data.py`), code-computed prop projections (`nba_prop_projection.py`), NBA qualitative metrics, and team profiles in `team_profiles/<season>/` |
| `_archive/` | Superseded material kept for reference |

There is no engine to run, no database to maintain, and no pipeline to keep alive. The knowledge
lives in these files; the computation happens ad hoc in the assistant's sandbox.

---

## Dual-Track Architecture

This knowledge base supports two completely distinct operating modes. Both share the same discipline and guardrails, but execute differently depending on your goal:

1. **NFL Research and Quantitative Value:** Discover candidates through recent production, role and matchup evidence, then add independent forecasts and price checks. Relies on `NFL-PROP-RESEARCH.md`, `prop_research.py`, KBA 01/05 and the numerical evaluator. The analyst recommendation and model-value verdict remain separate.
2. **Qualitative Reasoning Engine (Scheme-First):** A narrative and schematic framework. Used to find situational edges, exploit coaching schemes, and build correlated Same Game Parlays (SGPs). Relies heavily on KBA 03, 07, and team profiles. The output is a "Matchup Thesis" and a specific falsifier.

---

## Files

| File | Covers | Read when |
|---|---|---|
| **01 — Edge and Market Framework** | Odds conversion, vig, devigging (multiplicative/additive/power), EV, closing line value, market efficiency, sample size | Always. Every other file depends on these definitions |
| **02 — Form, Recency, and Stabilization** | Regression to the mean, stabilization points by stat and sport, lookback windows, telling a real regime change from a hot streak | Any argument built on "recent form" |
| **03 — Injury, Lineup, and Situational Context** | Injury impact by position and sport, usage redistribution, rest and travel, weather, officiating, home advantage | Before every bet |
| **`nfl_prediction_engine/nfl_statistical_foundations.md`** (was 04) | Which football metrics predict, which mislead, and the inputs the NFL simulation needs | Gathering NFL inputs |
| **`nba_reasoning_engine/nba_qualitative_metrics.md`** (was 04) | Reading NBA stats as evidence of tactical identity, without projecting scores | Building an NBA profile or Matchup Thesis |
| **05 — Simulation and Calibration Toolkit** | Empirical variance tables, Normal/Poisson/Dixon-Coles/Monte Carlo methods, prop distributions, correlation and parlays, Kelly, calibration, the sanity gate | Producing any number |
| **06 — Per-Sport, Per-Prop Evaluation** | The general prop recipe, then per-sport tables covering every common prop: drivers, distribution, context checks, traps | Pricing a specific bet |
| **07 — Reasoning Discipline and Guardrails** | Anti-hallucination rules for the assistant, human biases, the pass test, red flags | Every analysis; the assistant should re-read this each time |
| **08 — Staking and Bankroll** | Unit sizing, fractional Kelly and why full Kelly fails with estimated probabilities, variance expectations, operating rules, entertainment-budget framing | Deciding how much |
| **09 — Pre-Bet Checklist** | Analyst research, execution checks and separate model-value eligibility | Evaluating a candidate and before placing anything |
| **10 — Data Sources** | Where every input actually lives, by sport, plus retrieval discipline | Looking things up |
| **11 — LLM Operating Guide** | Project setup, paste-ready custom instructions, prompt templates, when to force sandbox execution, failure modes | Setting this up, and when output quality drifts |
| **12 — File Freshness and Project Access** | File inventories, source windows, snapshot consistency, updater publication and cross-platform access | Session freshness checks and profile updates |
| **`nfl_prediction_engine/sim_toolkit.py`** | Working reference implementation of everything in KBA 05. Runs a 50-check self-test via `python sim_toolkit.py` (nonzero exit on failure) | Give it to the sandbox |
| **`nfl_prediction_engine/track_a_evaluator.py`** | The Track A decision boundary: quote, evidence times, critical inputs, model status, anchor, settlement and edge rules checked together; returns BET / PASS / DIAGNOSTIC / ERROR with a brief and a log row | Every Track A verdict; give it to the sandbox with `sim_toolkit.py` |
| **`nfl_prediction_engine/prop_research.py`** and **`NFL-PROP-RESEARCH.md`** | Recent production, comparable roles, threshold support, alternate/main prices and analyst recommendations, with model-value verdicts separately; retains every candidate | NFL prop research and suggestions |
| **`nfl_prediction_engine/team_profiles/`** | 32 active NFL team tactical/metric profiles (`2026/`), archives, and instructional standard (`INSTRUCTIONAL-GUIDE.md`) | Before analyzing or pricing any NFL matchup |
| **`nba_reasoning_engine/NBA-OPERATING-GUIDE.md`** | How any agent handles "update team profiles", matchup analysis, and "best N bets today" | Every NBA request |
| **`nba_reasoning_engine/team_profiles/<season>/`** | Per team: written identity (`<team>.md`) and generated numbers (`data/<team>.md`); plus `schedule.md`, `CHANGES.md`, archives | Before any NBA analysis |

---

## Reading order

**First time:** 01 → 05 → 07 → 11. Those four are the spine: the market framework, the math, the
guardrails, and how to drive it.

**Per bet:** 09 (checklist) → whichever of 03, 04, 06 the bet needs.

**Occasionally:** 02, 08, 10 as reference.

---

## Number confidence convention

Used throughout so you know which figures to trust and which to verify:

- `[firm]` — mathematically exact, or verified by execution. Safe to rely on.
- `[approx]` — reasonable rule of thumb. A starting prior; replace with real data when available.
- `[drifts]` — era- or league-dependent. Verify against a current source before use.

---

## What was verified rather than asserted

The quantitative claims in KBA 05 and KBA 08 were executed, not recalled. Notably:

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

This knowledge base makes analysis better informed, better disciplined, and better sized. It does
not constitute a validated edge. There is no persistent calibration loop and no track record behind
the probabilities, which is exactly why the market anchor check and the shrinkage step are built
into the workflow rather than left optional.

The default assumption is that the closing line is sharper than anything assembled in a few
minutes, and the burden of proof sits with the bet. Under that assumption, most of the value here
is in the passes it produces, not the picks.
