# NBA Matchup Thesis Engine — Architecture

**Status:** revised after external review, 2026-10-06. Built so far: ingest (the profile
generator, v2) and the KB boundary (`kb.py`). Everything from `packet` on is design. Section 9
records the resolved decisions.

**Review update, 2026-10-06:** KBA 07/09/11 now distinguish Track B analysis from Track A
calculations and operator execution. Free web research is allowed under KBA 10 §4. No paid data
or model API is required; the default LLM workflow exports prompts and imports responses from
the operator's existing chat. These are design requirements, not implemented runtime guarantees.

**What it is:** Track B (qualitative, scheme-first) of betting-kb, as a program instead of a chat.
Given one NBA game, it produces a **Matchup Brief**: the core matchup dynamic, a thesis, a
falsifier, and a BET or PASS verdict per angle. It follows the KBA 11 Track B rules and the KBA 07
guardrails, and it never produces probabilities, projected scores, or stake sizes.

**Why a program and not a prompt:** a single chat turn can't enforce the rules that matter most.
In the chat version, the model decides for itself whether its inputs are fresh, whether it cited
them, and whether its own thesis survives scrutiny. The engine splits those jobs: the LLM reasons,
plain code checks what is mechanical (freshness, citation existence, market identity, dependency
invalidation, the verdict threshold), and a separate review stage judges what is semantic
(whether a cited fact actually supports a claim). KBA 07 A1 names the failure this targets: "a
highly persuasive, confident narrative built on assumed scheme tendencies."

**What the design guarantees, and what it doesn't:** traceability (every claim points at its
evidence and its premises) plus mechanical checks. It does not prove that the model reasoned
from the packet rather than from memory. A real fact ID can sit next to an unrelated claim; the
red team is there to catch that, and the red team can be wrong too.

---

## 1. Pipeline

```
 ingest ──► profile ──► packet ──► [1] game script ──► [2] player plots ──► [3] market reveal + angles ──► [4] red team ──► guardrails ──► brief
 (code)    (LLM, cached)  (code)     (LLM, no odds)      (LLM, no odds)        (LLM, sees odds)               (LLM)          (code)      (code)
```

| Stage | Kind | Input | Output | Enforces |
|---|---|---|---|---|
| ingest | code + source review | free `nba_api` + free web sources + user paste file | raw JSON/source excerpts, timestamped | KBA 07 A2 and KBA 10 §4: attributable, temporally relevant evidence |
| profile | LLM, cached ≤ 7 days | ingest raw | `team_profiles/<season>/<slug>.md` per team | Reusable tactical identity |
| packet | code | ingest + profiles + paste file | closed-world packet of numbered facts | Nothing outside the packet can be cited |
| 1. game script | LLM, **market withheld** | packet minus market | core dynamics, conditional branches | KBA 07 A3 steps 1–3; A2 conditional reads |
| 2. player plots | LLM, **market withheld** | packet minus market + stage 1 | per-player role/usage stories | KBA 07 B4 (usage pivot) |
| 3. market reveal + angles | LLM | packet incl. market + stages 1–2 | candidate angles, each with thesis, falsifier, confidence | KBA 07 C2: what is the market missing |
| 4. red team | LLM, separate adversarial call | packet + stages 1–3 | per angle: uphold / downgrade / kill, with reasons | KBA 07 B3, Part D |
| guardrails | code | everything above | final verdict per angle | KBA 07 A4/A5/A6, KBA 09 automatic passes |
| brief | code | guardrail output | `brief.md` + `brief.json` | KBA 11 Track B format |

### Why the market is withheld until stage 3

If the model sees the line first, it explains the line. Stages 1 and 2 build the matchup picture
blind, and stage 3 compares that picture to the market. A dynamic the model found on its own and
the market seems not to reflect is an angle. A dynamic the market already matches is a PASS. This
is the "market reveal": KBA 07 C2 ("what specifically is the market missing?") turned into a
process step, not just a question.

### Why the red team is a separate call

KBA 07 B3: "you chose the inputs." The model that wrote the thesis can't credibly attack it in the
same turn. Stage 4 gets a different system prompt whose only job is to break each angle. It runs
the Part D checks: the swapped-teams test, lazy narrative, uncited stats, a weak falsifier, and
"fits on a broadcast graphic". It can downgrade or kill an angle, but it can't upgrade one or
create a new one.

---

## 2. The closed-world packet

The core idea of the design. The packet is the **only** evidence the LLM stages may use. Every item
is a numbered fact with provenance:

```
Fact
  id            "F12"
  kind          stat | injury | lineup | rest | market | profile | note
  team, player  optional
  text          "BOS pace 95.6 (30/30), 2025-26 regular season"
  source        endpoint and parameters | web URL/publisher | attributable user paste | profile source chain
  retrieved_at  ISO timestamp with timezone
  effective_at  source as-of time for time-sensitive facts (separate from retrieval)
  data_window   season/date range for statistics; scope and sample size where available
  source_ref    saved response/excerpt supporting this claim
  tier          verified | derived | unverified
```

- **verified**: an attributable source directly supports the scoped claim and satisfies KBA 10
  §4. Free web pages and user pastes can qualify. A timestamp, URL, or search snippet alone cannot.
- **derived**: computed by code from verified facts (ranks, rest days).
- **unverified**: an LLM-written profile claim, or anything the user marks as unconfirmed. Scheme
  labels such as "drop coverage" are always unverified unless a sourced fact names them
  (`nba_qualitative_metrics.md` §0.4).

Structural knowledge from the KB itself (rules of the game, the KBA 07 guardrails) is cited by
section, as `K:<file>#<section>` IDs. It is never evidence about a current team.

### Claims and their dependencies

LLM stages don't return free prose; they return claims:

```
Claim
  id          "C7"
  stage       1 | 2 | 3
  text        "BOS concedes the league's 2nd-highest opponent 3PA share"
  basis       observation | inference | assumption
  subject     team / player / game the claim is about
  cites       fact or K: ids (an observation needs at least one fact)
  depends_on  claim ids this one rests on
```

Code checks what is mechanical: every cited ID exists; an observation's cited facts match its
subject (team, player) and data window where those fields exist; the dependency graph has no
cycles. The red team rules on whether each load-bearing claim is actually supported (section 4).

**Invalidation, not deletion.** When a claim fails a check or is ruled unsupported, it and every
claim that depends on it, directly or transitively, are marked invalid. An angle resting on an
invalid claim becomes PASS, and the brief shows the chain. Deleting the sentence while its
consequences survive is the failure this prevents.

### Market blinding

Market facts (`kind = market`) are stored in the packet but excluded from the stage 1 and 2
prompts. Odds can also leak in through prose (a profile noting that a total moved, an injury
note mentioning a line), so blind-stage prompts are built from an **allowlist** of fact kinds.
Free text (profiles, notes, news) is scanned for market terms (spread, total, line, odds,
moneyline, o/u, prices like -110). A flagged fact is excluded from the blind stages, or, if it
can't be excluded, the stage is recorded as `market_exposed` in the brief.

Stage 1 and 2 outputs are saved and hashed **before** stage 3 runs. Stage 3 may not edit them;
if seeing the market changes its view of a dynamic, it records a `revision` (which claim, what
changed, why) instead of silently rewriting the blind thesis.

Web research is permitted before or between stages. Newly found evidence must pass source review
and enter a new packet version before reasoning uses it; rerun affected stages. Preserve effective
times and source snapshots. Market-bearing content in news, profiles, and paste notes also counts
as market exposure: remove it from blind-stage inputs or mark the stage exposed. A web-capable
reasoner must not silently use search results outside its saved packet.

Packets are built for the requested game only: two teams, their profiles, the injury and lineup
paste, rest/schedule facts, and the market paste.

---

## 3. Inputs

| Input | Source | Freshness limit (settings.toml) |
|---|---|---|
| Team and player stats, rosters, coaches, play types | `nba_api` (existing generator fetch) | Same day |
| Team profile | `team_profiles/<season>/<slug>.md` | `profile_max_age_days = 7` |
| Injury report, minutes restrictions, confirmed starters | **Free official reports / attributable web reporting or user paste** (decision 9.1) | `injury_report_max_age_hours = 6`, plus superseding-news check |
| Odds: spread, total, moneyline, props, SGP prices | **Accessible sportsbook page or user paste** | `market_max_age_hours = 3`; operator reconfirms before placement |
| Rest / back-to-back / venue | `nba_api` `ScheduleLeagueV2` (rest from actual game dates; arena sequence only approximates travel) | Same day |
| Guardrail text | `_core_kb/` KBA 02, 03, 07, 10 + KBA 11 Track B/universal blocks (`kb.py`, exists); KBA 09 shared/Track B requirements define the checks | n/a; fingerprinted on each brief |

**Paste file:** one TOML file per game, filled in by you, e.g.
`data/inputs/2026-10-27_BOS-at-NYK.toml`; the format is documented in
`config/paste_example.toml`. It has `[game]`, `[injuries]`, `[lineups]`, `[market]` and `[[notes]]`
blocks, each with an `as_of` time. TOML is used because its datetimes carry a UTC offset: a time
without one is rejected rather than guessed, and so is a time in the future. The packet stage
stamps facts older than the freshness limit as stale. A stale critical input forces PASS
(section 5).

**Availability rule** (`Packet.availability`): a confirmed starter or a player listed `available`
is AVAILABLE; a listed designation (probable, questionable, doubtful, out) is that designation; a
player absent from a *fresh* report covering their team is AVAILABLE, because the NBA report lists
only designated players; anything else is UNKNOWN. Only AVAILABLE satisfies a critical dependency.

The paste file is a fallback and import format, not the only permitted source. Web evidence uses
the same provenance and freshness requirements. Reject future or timezone-ambiguous as-of times;
do not treat a freshly downloaded old report as a current report. No paid API is required.

**Ingest additions, in priority order.** The profile generator covers season-level team and
player stats only, which can't answer some questions the profile and thesis ask. These free
`nba_api` sources close the gaps. Each one is validated against a saved fixture before anything
relies on it. Until a source exists, its question is answered "unknown".

| Priority | Input | Answers | Source |
|---|---|---|---|
| 1 | Recent-window player minutes/usage alongside the full season; schedule and rest | Current roles; back-to-backs | `LeagueDashPlayerStats` date/last-N filters; `ScheduleLeagueV2` |
| 2 | Team and opponent shot location; key players' shot diet | Rim vs. corner vs. above-the-break exposure | `LeagueDashTeamShotLocations` (validate the opponent and player variants) |
| 3 | Common five-man units, player on/off | Who actually plays together; personnel-dependent mechanisms (raw on/off is confounded, not an injury adjustment) | `LeagueDashLineups`, `TeamPlayerOnOffDetails` |
| 4 | Home/road splits, clutch usage | Venue-sensitive claims; late-game usage in specific spots (narrow samples) | location filters; `LeagueDashTeamClutch` |

---

## 4. LLM stages: what each one returns

All four stages return structured JSON validated by pydantic (`schemas/reasoning.py`). If an
output fails validation, the stage is retried once. A second failure stops the run with no brief.
That's deliberate: a silent fallback would let an unchecked brief through.

**Stage 1 — Game script.** 1–3 `CoreDynamic`s, each a small graph of claims (section 2): the
mechanism (e.g. "NYK's rim pressure vs. BOS's 30th-ranked FT rate allowed…"), who dictates pace
and why. Every **critical dependency** (a player whose availability or minutes the dynamic needs)
is listed with its status from the packet: `confirmed | questionable | out | unknown`, plus any
minutes restriction. An unconfirmed critical dependency requires one branch per plausible state,
per KBA 07 A2.

**Stage 2 — Player plots.** For players whose role depends on the stage 1 dynamics: the role
change, the mechanism, and its claims. Expected "more/less shots, minutes, usage" is allowed;
numbers that aren't in the packet are not.

**Stage 3 — Market reveal + angles.** Zero or more `Angle`s:

```
Angle
  id            "A2"
  market_key    game, subject (team/player), stat, side, line, price, book, quote_time
  market_fact   the market fact id; market_key must equal that fact exactly (no re-typed lines,
                no mixing books)
  rests_on      stage-1/2 claim ids
  dependencies  critical facts/claims with status (inherited from stage 1, plus any new ones)
  branches      one per plausible state of each unconfirmed critical dependency:
                {state, thesis_holds: yes/no, why}
  thesis        claim id: how the dynamic produces this outcome at this line
  market_gap    quote:            the market fact id
                omission:         claim id: what specifically this price fails to reflect
                evidence:         ids supporting the omission
                counter_evidence: the strongest reason the price might already reflect it
  falsifier     actor, action, observable, and why it reverses the mechanism (KBA 07 A3.5)
  confidence    low | medium | high
```

Returning zero angles is a valid, expected result (KBA 07 A6). SGPs are out of scope for v1
(decision 9.5): stage 3 may note a correlated idea, but it is recorded as exploratory and always
PASS.

**Stage 4 — Red team.** Runs in a fresh context, with the packet and the stage 1–3 claims but
**not** the author's confidence levels. For each angle it works in this order:

1. List the unsupported premises: claims whose cited facts don't actually support them.
2. Gather the contrary evidence from the packet.
3. State the strongest competing explanation.
4. Rule on the falsifier: is it specific and observable?
5. Rule on the market gap: `supported` or `unsupported`.
6. Give a verdict: `uphold | downgrade | kill`.

It must return **exactly one** verdict per angle ID. A missing, duplicate or unknown ID is an
operational failure, not a pass. Verdicts are applied mechanically: a downgrade drops confidence
one level, a kill removes the angle, and an unsupported premise invalidates that claim and its
descendants (section 2). A different model for this stage is optional; neither a separate call
nor a separate model proves independence.

---

## 5. Guardrails (code, after the red team)

These run in order. The result is a final verdict per angle, plus the brief-level verdict: BET if
any angle survives, otherwise PASS.

"Mechanical" checks are decided by code. "Review" checks can't be decided by string matching, so
code only routes them: a lexical hit is a flag for the red team's judgment, never a verdict on its
own.

| Check | Kind | Rule source | Action |
|---|---|---|---|
| Cited ID unknown, observation with no fact, subject/window mismatch, dependency cycle | mechanical | KBA 11 universal 1 | Claim invalid → descendants invalid → dependent angles PASS |
| Red team ruled a premise unsupported | review → mechanical | KBA 07 A1, D | Same invalidation chain |
| `market_key` differs from its market fact (line, price, book, side) | mechanical | KBA 07 A2 | Angle → PASS |
| Market gap missing, or ruled `unsupported` | review → mechanical | KBA 07 C2, A6 | Angle → PASS, whatever its confidence |
| A critical dependency is stale or not `confirmed` | mechanical | KBA 07 A2/C4, KBA 09 | Angle → PASS pending confirmation; branches kept in the brief |
| Branches disagree on whether the thesis holds | mechanical | KBA 07 A5 | Angle → PASS |
| Falsifier missing any of actor / action / observable / reversal | mechanical | KBA 07 A3 | Angle → PASS. Specificity is judged by the red team, not by length |
| Lexical flags (word-boundary, context-aware): lock, guaranteed, can't lose, hammer, pound, revenge, must-win, "due" (but not "due to") | flag | KBA 07 A4, B2 | Sent to red team. The renderer never prints the banned words as the engine's own voice |
| Forecast language outside quoted facts: percentages, "x in y", projected score, fair line, EV | mechanical | KBA 11 Track B 2 | The stage output fails validation and is retried once, then an operational failure. Never stripped while its conclusion survives |
| Red team coverage incomplete | mechanical | section 4 | Operational failure; no brief verdicts |
| Confidence below `bet_min_confidence` after the red team | mechanical | settings `[policy]` | Angle → PASS |
| SGP | mechanical | decision 9.5 | Always PASS (exploratory) in v1 |

Guardrails can only lower a verdict, never raise one. Every action is recorded in the brief, so
you can see why an angle died, including the full reasoning for killed and PASS angles, not
just the survivors.

Apply KBA 09 shared and Track B analysis checks only. Track A's devigging, numerical shrinkage,
probability thresholds, and probability logging are not Track B requirements. Execution checks
(final quote/status confirmation, shopping, flat-unit sizing, limits, logging) belong to the
operator; the brief must say they remain to be completed rather than imply engine approval.

---

## 6. The Matchup Brief

`brief.md` follows KBA 11 Track B order:

1. **Inputs**: sources and retrieval times; KB fingerprint; model; paste-file timestamps; any
   blind stage marked `market_exposed`
2. **Unverified context**: every unverified fact used, stated plainly
3. **Core Matchup Dynamic** (stage 1)
4. **Matchup Thesis** per surviving angle, with player plots where relevant
5. **Falsifier** per angle
6. **Verdict** per angle (BET / PASS + confidence + the targeted line and price), then the
   red-team and guardrail actions that changed anything

`brief.json` holds the same content, plus the packet hash, for later logging. The brief never states a
stake. Staking stays with you under KBA 08 (decision 9.4).

BET means an analytical recommendation at the cited quote, subject to the operator's execution
checks. PASS means insufficient support on available evidence, not proof of market efficiency.
Operational failures are recorded separately from analytical PASS results.

---

## 7. Package layout

```
nba_reasoning_engine/
  nba_team_profile_generator.py   kept as the user-facing CLI; becomes a thin wrapper
  nba_qualitative_metrics.md
  config/settings.toml            exists
  docs/ARCHITECTURE.md            this file
  team_profiles/<season>/         LLM-written profiles
  data/                           git-ignored
    tmp/                          generator runs (exists)
    inputs/                       paste files
    runs/<run-id>/                manifest.json, packet.json, stage1-4 prompts + responses,
                                  guardrails.json, brief.md, brief.json (section 7.1)
  src/nba_thesis/
    __init__.py, config.py, kb.py exist
    schemas/common.py             BUILT  Confidence, Tier, FactKind, Availability, Fact
    schemas/packet.py             BUILT  Packet, GameInfo, MarketKey, InjuryEntry
    schemas/reasoning.py          BUILT  Claim, Dependency, Branch, CoreDynamic, PlayerPlot, Angle,
                                         MarketGap, Falsifier, Revision, RedTeamVerdict, stage outputs
    claims.py                     BUILT  citation/subject/blinding/stage-order checks, cycles, invalidation
    schemas/brief.py              Brief, GuardrailAction
    ingest/paste.py               BUILT  parse + check the TOML paste file
    packet.py                     BUILT  assemble the closed-world packet from generator packet.json
                                         files, the paste file and saved profiles
    ingest/nba_stats.py           later: fetch/distill moved out of the generator script (packet.py
                                         reads the generator's packet.json until then)
    profile.py                    build or reuse cached profiles, manifests (section 7.2)
    reasoning/llm.py              prompt export + response import; optional provider adapter only if separately authorized
    reasoning/stages.py           the four stages
    reasoning/prompts/*.md        one system prompt per stage (package data, already in pyproject)
    guardrails.py                 section 5, pure functions
    brief.py                      render md + json
    runs.py                       run IDs, manifest, atomic completion, replay (section 7.1)
    cli.py                        nba-thesis entry point (already in pyproject)
  tests/
```

**CLI:**

```
nba-thesis profile BOS                      # fetch + generate/refresh one profile
nba-thesis run BOS NYK --inputs data/inputs/2026-10-27_BOS-at-NYK.md
nba-thesis replay data/runs/<run-id>        # exact replay, or --reevaluate under current guardrails (new run)
nba-thesis check                            # KB present, settings valid, track isolation; no API key required in manual mode
```

`replay` exists so guardrail changes can be tested against real past runs without new LLM work.
It's the same idea as the generator's `--from-raw`.

### 7.1 Runs, manifests and replay

- **Run IDs are unique and immutable:** `<date>_<away>-at-<home>_<8-hex>`. Nothing ever writes into
  another run's folder.
- **`manifest.json`** records the packet hash and source snapshot references, the original
  evaluation time, a settings snapshot, the KB fingerprint and text, every stage prompt and
  response, schema and code versions, and per-stage status and errors.
- **Completion is atomic.** A run is built in a temporary folder and renamed once complete, so a
  crash never leaves a half-written brief next to an old one.
- **A failed run** keeps its manifest with `status: failed` and any valid partial analysis, but
  issues no market verdict. Operational failure is never reported as an analytical PASS.
- **Replay has two modes.** Exact replay re-applies the original guardrails at the original
  evaluation time from the manifest, so freshness verdicts don't change because today is later.
  `--reevaluate` applies current guardrails and writes a *new* run that references the old one.

### 7.2 Profile manifests

A profile's age says nothing about whether its sources are still current, so each saved profile
gets `<slug>.manifest.json`: the source run ID (the generator already stamps it in the profile
header), packet hash, roster and coaching hashes, metrics-guide hash, data windows, and
generation time. A cached profile is reused only if it is under 7 days old **and** a fresh roster
and coaching fetch matches its hashes. Otherwise it is regenerated. Import (manual mode) checks the
four headings and that the header's source run exists, then writes the manifest.

---

## 8. Testing

- **Code stages** (ingest distill, paste parsing, packet, guardrails, brief): unit tests on
  fixtures, offline. **Built:** the generator's fetch states (preseason fallback, lone missing
  team, small-sample baseline, unavailable roster, partial play types, malformed response) and a
  trimmed real BOS run as a regression fixture (`tests/fixtures/`).
- **LLM stages:** the client is injected, and tests use canned stage JSON. Beyond schema
  validation and retry-once, they cover the failure paths, not just the happy path:
  - leakage: market text in profiles, notes and news must not reach stages 1–2
  - invalidation: a dependent claim must not survive the removal of its premise
  - red-team coverage: missing, duplicate and unknown angle IDs
  - market identity: a mismatched market key and a re-typed line
  - unconfirmed dependencies and minutes restrictions
- **Guardrails:** for each row of section 5, a case that should trip it **and** a near-miss that
  shouldn't. Examples: "due to injury" is not a "due" flag; "seven chances in ten" is forecast
  language.
- **Runs:** run-ID uniqueness, atomic completion, and exact vs. re-evaluated replay.
- **Reasoning quality:** canned JSON can't test it. Keep a small set of human-scored adversarial
  games run through the manual workflow, and re-score it when prompts change.
- No routine test calls a model or `nba_api`.

---

## 9. Decisions (resolved 2026-10-06, after review)

1. **Injury and odds input.** Free web sources and user pastes, with the provenance and effective
   timestamps required by KBA 10 §4. Prefer official injury reports and the actual sportsbook
   quote; use a paste when a page is inaccessible. No paid odds or injury API.
2. **Packet evidence and live web research.** Allow web discovery before or between stages, then
   validate and snapshot each useful claim into a versioned packet. Rerun affected stages when
   evidence changes. The packet constrains what can support a thesis, not where research may occur.
3. **Who writes profiles.** Default: export the generator prompt, use the operator's existing chat,
   and import/save its profile with evidence provenance. A paid model API is not a prerequisite;
   any future automatic provider adapter requires a separate change to the access policy.
4. **Staking.** `kb.py` blocks KBA 08 (Kelly math invites probabilities). Recommended: the brief
   gives a verdict and confidence only, and you size by your own KBA 08 rule (flat units fit
   Track B, which has no probabilities to feed Kelly).
5. **Markets in scope for v1: singles only.** Spread, total, moneyline and player props. A
   moneyline settles on a different event than the spread, so it stays. SGPs are exploratory and
   always PASS in v1: a causal link between legs says nothing about whether the combined price is
   attractive, and Track B has no qualitative way to establish that yet. Every single must still
   pass the supported-market-gap gate (section 5). The engine must not invent hold, joint
   probabilities, or +EV.
6. **Cost.** No paid APIs, including model APIs, in the default workflow. Keep four separate
   reasoning stages via exported prompts/imported responses and cache profiles with provenance.
   Existing model/effort settings are inactive placeholders for an optional future adapter, not
   a requirement to purchase access. Manual mode still needs structured-output validation and
   separate stage-4 context; exported prompts must not accidentally include prior chat history.

## 10. Out of scope for v1

Whole-slate runs, bet logging and result tracking, any calibration of confidence against results
(KBA 07 B1: short-run results say little), and Track A cross-checks. `brief.json` is shaped so
logging can be added without changing the pipeline.
