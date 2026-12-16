# NFL Team Profiles — Instructional Guide & Operational Standard

**Use this file for:** creating, maintaining, and updating persistent team profiles under `nfl_prediction_engine/team_profiles/2026/`. This is the canonical reference for profile structure, data discipline, weekly review workflows, and prompt templates.

---

## 1. Directory Structure & Path Conventions

All active and historical profiles follow this standardized hierarchy:

```
nfl_prediction_engine/team_profiles/
├── README.md                           # Master index of all 32 active team profiles
├── INSTRUCTIONAL-GUIDE.md              # This document (schema, philosophy, weekly prompt)
└── 2026/                               # Current season active workspace
    ├── arizona-cardinals.md            # Active profiles (all 32 NFL teams)
    ├── ...
    ├── washington-commanders.md
    ├── sources/                        # Visual charts, PFF snapshot images, source tables
    └── archive/                        # Preserved prior-week historical baselines
        ├── week-1/                     # Week 1 baseline profiles (preserved before W2 updates)
        └── week-2/                     # Week 2 snapshot archive (created at Week 3 rollover)
```

**Rule on File Paths:**
- **Active Profiles:** Always reside directly in `nfl_prediction_engine/team_profiles/2026/<team-slug>.md`.
- **Weekly Archives:** Prior week iterations are copied to `nfl_prediction_engine/team_profiles/2026/archive/week-<N>/` before new weekly data is applied, preserving the audit trail.
- **Do not create ad-hoc directories** such as `Claude outputs/` or flat `teams/`. All tools and sessions must read and write to `nfl_prediction_engine/team_profiles/2026/`.

---

## 2. Core Philosophy & Epistemic Guardrails

**Generated data pages:** `2026/data/<team-slug>.md` and `2026/data/INDEX.md` are written by
`nfl_team_data.py` (run by `update_nfl_data.py`) from nflverse play-by-play, schedule and FTN
captures only. Use them for current numbers; never hand-edit them. The six-section written
profiles keep their own release dates and provider fields.
Written current-season profiles built on those pages live in `<season>/current/<team>.md`; the weekly procedure is `../NFL-OPERATING-GUIDE.md` §2.

**Freshness publication:** After a completed profile/JSON update, run
`python freshness_manifest.py` from the repository root. The current Week 5 publisher already
does this after publishing its audited release. It generates season `CURRENT.md` (per-profile
week, as-of, windows and integrity) and root `MANIFEST.md` / `MANIFEST.json`. Retain each provider's
older window; the next fixture week is not the statistical cutoff. A manifest refresh alone
does not certify a new profile release. See [KBA 12](../../_core_kb/12-file-freshness-and-project-access.md).

Profiles are built on the principles established in **Knowledge Base Articles 01 through 11**:

### A. Epistemic Rigor (`UNVERIFIED` $\neq$ 0)
- Missing or unretrieved metrics must be explicitly tagged as **`UNVERIFIED`**. Never replace a missing field with zero, and never infer scheme baselines from memory or general reputation.
- **Provider Conflicts & Scraper Artifacts:**
  - Watch for provider loops (e.g., SumerSports repeating duplicate `22.29%` 12-personnel across unrelated teams).
  - Watch for sign-convention flips (e.g., SumerSports defensive EPA vs. Sharp defensive stats having identical magnitude but opposite signs).
  - Treat all-zero rows (e.g., 0.0% man, 0.0% zone) as missing/unverified rather than real zero.
  - Verify surprising roster transactions against primary news sources before rejecting or accepting them (e.g., in-season trades or un-retirements).

### B. Stabilization & Anti-Recency Discipline (KBA 02)
- In the NFL ($N = 17$ games), early-season data is noise-dominated. Two games of data is not a settled baseline.
- **Process vs. Outcome:** A 2–0 record does not equal an elite team. Always separate the final score and turnover luck from underlying down-by-down efficiency (EPA/play, success rate, pressure rate).
- When updating profiles, accumulate the multi-game sample rather than replacing it with single-game snapshots.

### C. Falsification-First Matchup Modeling
- Every matchup lever must feature a concrete **falsifier**, registered before the game with its observable, provider definition, direction, threshold, threshold basis and minimum sample (`sources/week<N>-hypotheses.json`).
- Select a lever by comparing pass and rush opportunities against **compatible baselines** (offense above the league mean plus opponent allowed above the league mean, same provider), not raw sums. Without a named football mechanism (personnel, protection, coverage, scheme) a lever is a **screening candidate**, and the profile says so.
- The weekly audit reports two things separately: whether the selected **directional component** was supported, contradicted, under-sampled or not tested, and whether the **mechanism** was tested. Without compatible charting the mechanism stays Inconclusive. One game's sign neither confirms nor falsifies a hypothesis, a cutoff that did not trigger is not confirmation, and none of it is model calibration.

### D. Analysis Always Runs; Bets Need Confirmed Critical Inputs
- Missing **secondary** inputs (PROE, motion, situational pace, pressure splits) are tagged `UNVERIFIED` for honesty and **do not block analysis or pricing**: substitute a labeled league-average or free-source prior, widen nothing silently, and keep going.
- **Critical** inputs are different: starting QB, key linemen, the skill players a role depends on, and outdoor weather. Analysis still runs (price the plausible scenarios separately), but an actionable **BET** requires them confirmed by dated evidence. Until then the verdict is PASS, with the scenario numbers shown.
- Every answer gives a projection, the devigged market comparison and a verdict. The verdict comes from `track_a_evaluator.evaluate()`: BET, PASS (with reasons), DIAGNOSTIC (computed, not stakeable) or ERROR (bad input). Refusing to analyze is never the answer; neither is a BET the evaluator did not return.

---

## 3. The Standard "Living Team Profile" Schema

Every profile in `nfl_prediction_engine/team_profiles/2026/` should follow this 6-part standardized layout:

```markdown
## [Team Name] — Tactical & Metric Profile

**Snapshot:** [Retrieved Date/Time UTC + Local] | **Sample Window:** 2026 Regular Season [Weeks 1–N] ([Record])
**Next Opponent:** [Opponent, Week N+1, Date, Time, Venue]
**Canonical Sources:** SumerSports (EPA/play), Sharp/PFF (Trench/Pace), Official Team Report (Injuries)
**Reliability & Extraction Flags:** [Document any provider conflicts, missing scrapers, or sign inversions]

---

### 0. Weekly Matchup & Falsifier Audit (Week-over-Week Tracking)
- **Previous Matchup Result:** [Score, Opponent, brief game-script context]
- **Best Feature Hypothesis:** Directional component **[supported / contradicted / insufficient sample / not tested]**; mechanism **[Inconclusive / tested: …]**. Prior: [quoted hypothesis] Observed: [metric, value, sample, provider, expected direction, minimum]
- **Worst Feature Hypothesis:** [same two-part form]
- **Falsifiers Triggered:** [Each pre-registered cutoff: Triggered / Not triggered / Inconclusive (sample), with value, n and cutoff. A triggered cutoff contradicts only its directional component.]

### 1. Identity & Scheme Baselines
- **Coaching Staff:** HC: [Name] | OC: [Name] | DC: [Name]
- **Personnel Groupings (Sample: [N] plays):** 11 Personnel: **[X]%** | 12 Personnel: **[Y]%** | 13 Personnel: **[Z]%**
- **Scheme Rates:** PROE: **[X]%** ([Rank/Status]) | Motion Rate: **[X]%** | Situation-Neutral Seconds/Play: **[X]s**
- **Defensive Base & Tendencies:** Nominal Front: **[3-4 / 4-3 / Nickel]** | Blitz Rate: **[X]%** | Man Rate: **[X]%** | Zone Rate: **[X]%**

### 2. Offensive Profile (Efficiency & Vectors)
- **Cumulative Team Efficiency:** EPA/play: **[X]** ([Rank/32]) | EPA/pass: **[X]** ([Rank]) | EPA/rush: **[X]** ([Rank]) | Success Rate: **[X]%**
- **Passing Vector:** QB1 [Name]: EPA/play **[X]** ([N] QB plays), Completion: **[X]%**, aDOT: **[X]**, TTT: **[X]s**, Scramble Rate: **[X]%**, Pressure Allowed: **[X]%**, No-Blitz Pressure Allowed: **[X]%**
- **Rushing Vector:** Primary RB [Name]: **[N] carries, [X] EPA/rush, [X]% success** | Rush Stuff Rate Allowed: **[X]%**
- **Structural Strength:** [1–2 sentences on verified high-efficiency mechanisms]
- **Structural Vulnerability:** [1–2 sentences on verified pass-pro, turnover, or early-down bottlenecks]

### 3. Defensive Profile (Efficiency & Funnels)
- **Cumulative Defensive Allowed:** EPA/play Allowed: **[X]** ([Rank/32]) | EPA/pass Allowed: **[X]** | EPA/rush Allowed: **[X]** | Success Allowed: **[X]%**
- **Pass Defense & Pressure:** Pressure Generated: **[X]%** | No-Blitz Pressure: **[X]%** | Sack Conversion: **[X]%**
- **Run Defense:** Rush Stuff Rate: **[X]%** | Yards Before Contact (YBC) Allowed: **[X]**
- **Defensive Funnel Read:** [Pass-funnel / Run-funnel / Neutral, with opponent adjustments noted]

### 4. Key Personnel & Star Baselines
- **Primary Weapons (Trailing Window / Cumulative):**
| Player | Pos | Target Share | Route Share | YPRR | Explosive (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| [Name] | WR1 | **[X]%** | **[X]%** | **[X]** | **[N]** | [Role description] |
- **Trench & Injury Status (Report Date: [Date]):**
  - *Offensive Line (LT–RT):* [Starters and practice status: FP/LP/DNP/Out]
  - *Front Seven / Secondary Key Absences:* [Key starters and practice status]

### 5. Upcoming Matchup Indicators & Falsifiers (Week [N+1] vs. [Opponent])
- **Primary Matchup Advantage ([screening candidate / mechanism: …]):** [Vector, its opportunity versus compatible league baselines, both vectors' scores compared before selection, and the football mechanism if one is named]
- **Primary Matchup Risk ([screening candidate / mechanism: …]):** [Same form, opponent offense against this defense]
- **Active Falsifiers (pre-registered in [sources/week<N>-hypotheses.json]):** [Observable, provider definition, direction, threshold and its basis, minimum sample]
- **Uncertainty & Gating Flags:** [UNVERIFIED secondary inputs (use labeled priors and continue) versus critical inputs that must be confirmed before a BET]
```

---

## 4. Master Weekly Review & Update Prompt

Paste this prompt template into your LLM assistant at the beginning of each game week (Tuesday/Wednesday after all games conclude) to refresh team profiles before running matchup prompts:

```markdown
You are an NFL betting analyst operating under the knowledge base rules in KBA 01–11. 
We are performing the weekly refresh for: [TEAM NAME] entering Week [UPCOMING WEEK NUMBER].

Existing Profile: nfl_prediction_engine/team_profiles/2026/[TEAM_SLUG].md
Recent Game: Week [COMPLETED WEEK] vs [OPPONENT] (Score: [AWAY] - [HOME])

New Data Inputs:
- Box Score / Participation: [PASTE OR ATTACH BOX SCORE & SNAP DATA]
- Updated Provider Tables (SumerSports / Sharp / PFF): [PASTE RECENT METRIC LINES]
- Official Practice Report: [PASTE WED/THU/FRI PRACTICE REPORT]
- Upcoming Game: Week [UPCOMING WEEK] vs [NEXT OPPONENT] at [VENUE]

Execution Instructions:
1. Audit Prior Hypotheses (Section 0):
   - Evaluate last week's advantage and risk levers against their pre-registered records.
   - Report the directional component (supported / contradicted / insufficient sample / not tested) separately from the mechanism (Inconclusive unless compatible charting tests it). Did each registered cutoff trigger?
   - Separate outcome (W/L) from underlying efficiency per KBA 02/07. One game is not calibration.
2. Update Cumulative Baselines (Sections 1–3):
   - Update team EPA/play, EPA/pass, EPA/rush, and success rate to the new cumulative sample.
   - Refresh QB dropback efficiency, pressure allowed, and running back splits.
   - Maintain the 'UNVERIFIED' tag for any unretrieved or compromised metric.
3. Refresh Personnel, Usage & Trench State (Section 4):
   - Update target shares, routes run, and YPRR for primary pass catchers.
   - Update trench health and key defensive starters based on the latest practice report.
4. Set Matchup Indicators & Falsifiers (Section 5):
   - Compare pass and rush opportunities against compatible league baselines, then state 1 primary advantage and 1 primary risk against [NEXT OPPONENT]. Label each a screening candidate unless you name the football mechanism.
   - Register at least 1 concrete falsifier per lever: observable, provider definition, direction, threshold and basis, minimum sample.
   - List which inputs are critical (must be confirmed before a BET) and which are secondary (labeled priors).

Output the updated profile strictly following the canonical 6-section schema in INSTRUCTIONAL-GUIDE.md.
```

---

## 5. Weekly Workflow Schedule

| Day | Focus | Action |
|---|---|---|
| **Tuesday** | Post-MNF Audit & Ingestion | Archive Week $N-1$ files to `archive/week-<N-1>/`. Capture sources (immutable, hashed manifest). Build evidence, then stage, audit and publish the profiles; the publish step converts the JSON and writes `active-release.json`. Complete Section 0 against the registered hypotheses. |
| **Thursday** | Trench & Mid-Week Practice Update | Ingest Thursday official injury reports. Update offensive line and front-seven health in Section 4. Republish through the same staged step so Markdown and JSON stay bound. |
| **Friday / Saturday** | Final Gating & Matchup Generation | Check final designations (Out / Doubtful / Questionable). Run cross-profile matchup analysis at any time; price with `sports_sim` and decide with `track_a_evaluator.evaluate()`. Unconfirmed critical inputs give PASS with scenario numbers, not a refusal. |
