## Atlanta Falcons — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-09-23 14:31 UTC / 2026-09-23 10:31 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–2 (Record: 0–2).
- **Next Opponent:** Week 3 at Green Bay Packers; Thu Sep 24, 2026, 8:15 p.m. ET; Lambeau Field, Green Bay, WI. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-3); [venue list](https://nflschedules.com/weeks/2026/week-3/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [NFL standings](https://www.nfl.com/standings/league/2026/reg) and [Week 2 results](https://www.nfl.com/scores/2026/week-2).
- **Provider Data Timestamps:** SumerSports team/personnel pages: 09-22-2026 04:37 AM EST (provider label); QB/WR/TE pages: 09-23-2026 05:22 AM EST. Week 2 Monday result is included in both team tables. NFL Week 3 final injury-status article updated September 27, 2026; profile review addendum September 28, 2026.
- **Reliability & Extraction Flags:** SumerSports EPA is offense-signed; lower defensive EPA allowed is better. EPA/pass and EPA/rush ranks below are Python-sorted from published two-decimal values (ties shared); provider EPA/play table order was checked. Published total offensive EPA divided by the personnel-page play count reconciles with rounded EPA/play for this team; rounding tolerance 0.011 EPA/play. Provider success is not KBA 04 down/distance success. Personnel rows were screened for denominator mismatch/sum over 100%; missing groups stay UNVERIFIED. Sharp pressure tables retrieved earlier in the project were stale after Week 1. Sharp-versus-Sumer defensive EPA sign reconciliation for the same two-game window is UNVERIFIED; no blending. Four-man rush, PROE, motion, no-blitz pressure, route share and explosive receptions lack a verified current series.

### 0. Weekly Matchup & Falsifier Audit (Week 2)

- **Previous Matchup Result:** Carolina Panthers 34, Atlanta Falcons 3. Two games remain noise dominated; 0–2 is an outcome, while -0.44 offensive and -0.14 allowed EPA/play are provisional process reads.
- **Best Feature Hypothesis:** the projected defensive edge did not contain Carolina's 34 points; pass EPA allowed is now −0.06 after a strong Week 1. **Verdict: Falsified.**
- **Worst Feature Hypothesis:** the low-ceiling QB/offense risk persisted: three points, −0.44 cumulative offensive EPA/play. **Verdict: Confirmed.**
- **Falsifiers Triggered:** Literal aDOT/completion improvement for Rush was slight, but did not lift efficiency; no quantitative threshold was stated.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Kevin Stefanski / Tommy Rees / Jeff Ulbrich (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 124 charted plays):** 11: 55.65% | 12: 30.65% | 13: 11.29%. Denominator and sum checks passed for shown rows. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **UNVERIFIED** | Situation-neutral seconds/play **UNVERIFIED**.
- **Defensive Base & Tendencies:** Nominal front **UNVERIFIED** | Blitz **UNVERIFIED** | Man **UNVERIFIED** | Zone **UNVERIFIED** | Four-man rush **UNVERIFIED**.

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.44 (32/32)** | EPA/pass **-0.72 (32/32)** | EPA/rush **-0.18 (T-25/32)** | Provider success **38.71%**; Weeks 1–2. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Cooper Rush: EPA/play **-0.75** (46 QB plays), completion **56.41%**, aDOT **5.03**, time to throw **2.38 s**, scramble rate **4.35%**; Jack Strand: EPA/play **-0.60** (19 QB plays), completion **53.33%**, aDOT **2.93**, time to throw **2.47 s**, scramble rate **10.53%**. Pressure allowed **UNVERIFIED**; no-blitz pressure allowed **UNVERIFIED**. QB table lists plays, not a confirmed team dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/).
- **Rushing Vector:** Team EPA/rush **-0.18**; B. Robinson: 37 carries, -0.12 EPA/rush, 43.24% provider success; rush stuff rate allowed **UNVERIFIED**. [SumerSports RB](https://sumersports.com/players/running-back/) (updated 09-23-2026 06:22 AM ET; abbreviated RB names as published).
- **Structural Strength:** Best available two-game attack vector is rushing (-0.18 EPA per corresponding play). Treat the rank as provisional.
- **Structural Vulnerability:** Weaker attack vector is passing (-0.72 EPA per corresponding play); protection, game script and opponent strength require separate verification.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.14 (9/32)** | EPA/pass allowed **-0.06 (15/32)** | EPA/rush allowed **-0.29 (2/32)** | Provider success allowed **37.10%**; Weeks 1–2. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **UNVERIFIED** | No-blitz pressure **UNVERIFIED** | Sack conversion **UNVERIFIED**.
- **Run Defense:** Rush stuff rate **UNVERIFIED** | Yards before contact allowed **UNVERIFIED**.
- **Defensive Funnel Read:** Passing has the higher allowed EPA (-0.06); provisional relative funnel only, with no opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published two-game season table; individual exposure windows may differ):** Target share and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Routes run are shown to retain denominator context.

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Drake London | WR | 18% | UNVERIFIED | 1.74 | UNVERIFIED | 46 routes run; provider share exposure may differ by games played |
| Austin Hooper | TE | 8% | UNVERIFIED | 0.77 | UNVERIFIED | 26 routes run; provider share exposure may differ by games played |
| Kyle Pitts | TE | 8% | UNVERIFIED | 0.39 | UNVERIFIED | 38 routes run; provider share exposure may differ by games played |
| B. Robinson | RB | 28% | UNVERIFIED | UNVERIFIED | UNVERIFIED | 11 catches; routes not published in RB table |

- **Trench & Injury Status (Week 3 final report; NFL article updated September 27):** OL: no player listed; defense: DE Samson Ebukam OUT (hamstring), CB Billy Bowman Jr. QUESTIONABLE (Achilles). [NFL Week 3 injury report](https://amp.nfl.com/news/nfl-week-3-injury-report-player-statuses-for-all-16-games). These are pregame designations, not game-day inactives or a complete IR list.

### 5. Week 3 Matchup Indicators & Falsifiers (vs. Green Bay Packers)

- **Primary Matchup Advantage:** Atlanta Falcons run defense (-0.29 allowed EPA/rush) against Green Bay Packers rushing (-0.43 EPA/rush). This is the strongest signed two-game vector contrast available, a hypothesis rather than a priced edge.
- **Primary Matchup Risk:** Atlanta Falcons passing (-0.72 EPA/pass) against Green Bay Packers pass defense (+0.01 allowed EPA/pass). This is the weakest signed contrast and requires game-script/personnel adjustment.
- **Active Falsifiers:** If Green Bay Packers produces >0.00 Week 3 EPA/rush on at least 15 designed rushes, the proposed run-defense lever fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: PROE, motion, situation-neutral pace, coverage and four-man rush splits, fresh cumulative pressure allowed/generated and rush-stuff rates, route shares and 20+ receptions, game-day inactive/participation confirmation and IR/depth-chart completeness, opponent-adjusted rates and two-game shrinkage, current market price and devigged comparison, calibration, and game-day weather where relevant. Apply league priors and variance shrinkage for UNVERIFIED inputs; do not block pricing or analysis.
