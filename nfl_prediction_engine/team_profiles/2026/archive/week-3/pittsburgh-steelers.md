## Pittsburgh Steelers — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-09-23 14:31 UTC / 2026-09-23 10:31 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–2 (Record: 1–1).
- **Next Opponent:** Week 3 vs. Cincinnati Bengals; Sun Sep 27, 2026, 1:00 p.m. ET; Acrisure Stadium, Pittsburgh, PA. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-3); [venue list](https://nflschedules.com/weeks/2026/week-3/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [NFL standings](https://www.nfl.com/standings/league/2026/reg) and [Week 2 results](https://www.nfl.com/scores/2026/week-2).
- **Provider Data Timestamps:** SumerSports team/personnel pages: 09-22-2026 04:37 AM EST (provider label); QB/WR/TE pages: 09-23-2026 05:22 AM EST. Week 2 Monday result is included in both team tables. NFL Week 3 final injury-status article updated September 27, 2026; profile review addendum September 28, 2026.
- **Reliability & Extraction Flags:** SumerSports EPA is offense-signed; lower defensive EPA allowed is better. EPA/pass and EPA/rush ranks below are Python-sorted from published two-decimal values (ties shared); provider EPA/play table order was checked. Published total offensive EPA divided by the personnel-page play count reconciles with rounded EPA/play for this team; rounding tolerance 0.011 EPA/play. Provider success is not KBA 04 down/distance success. Personnel rows were screened for denominator mismatch/sum over 100%; missing groups stay UNVERIFIED. Sharp pressure tables retrieved earlier in the project were stale after Week 1. Sharp-versus-Sumer defensive EPA sign reconciliation for the same two-game window is UNVERIFIED; no blending. Four-man rush, PROE, motion, no-blitz pressure, route share and explosive receptions lack a verified current series.

### 0. Weekly Matchup & Falsifier Audit (Week 2)

- **Previous Matchup Result:** New England Patriots 20, Pittsburgh Steelers 3. Two games remain noise dominated; 1–1 is an outcome, while -0.39 offensive and -0.26 allowed EPA/play are provisional process reads.
- **Best Feature Hypothesis:** the defense stayed strong (−0.26 allowed EPA/play cumulative) even in defeat. **Verdict: Confirmed.**
- **Worst Feature Hypothesis:** The low-efficiency portion is supported by three points and −0.39 cumulative offensive EPA/play; the named protection mechanism lacks a Week 2 pressure-allowed rate. **Verdict: Inconclusive.**
- **Falsifiers Triggered:** No direct Week 2 pressure-rate verification; exact pressure falsifier UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Mike McCarthy / Brian Angelichio / Patrick Graham (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 131 charted plays):** 11: 68.70% | 12: 23.66% | 13: UNVERIFIED. Denominator and sum checks passed for shown rows. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **UNVERIFIED** | Situation-neutral seconds/play **UNVERIFIED**.
- **Defensive Base & Tendencies:** Nominal front **UNVERIFIED** | Blitz **UNVERIFIED** | Man **UNVERIFIED** | Zone **UNVERIFIED** | Four-man rush **UNVERIFIED**.

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.39 (31/32)** | EPA/pass **-0.48 (31/32)** | EPA/rush **-0.22 (27/32)** | Provider success **33.59%**; Weeks 1–2. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Aaron Rodgers: EPA/play **-0.47** (89 QB plays), completion **59.49%**, aDOT **7.92**, time to throw **2.65 s**, scramble rate **1.16%**; Mason Rudolph: EPA/play **-0.62** (2 QB plays), completion **0%**, aDOT **6**, time to throw **1.78 s**, scramble rate **50%**. Pressure allowed **UNVERIFIED**; no-blitz pressure allowed **UNVERIFIED**. QB table lists plays, not a confirmed team dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/).
- **Rushing Vector:** Team EPA/rush **-0.22**; J. Warren: 21 carries, -0.19 EPA/rush, 33.33% provider success; rush stuff rate allowed **UNVERIFIED**. [SumerSports RB](https://sumersports.com/players/running-back/) (updated 09-23-2026 06:22 AM ET; abbreviated RB names as published).
- **Structural Strength:** Best available two-game attack vector is rushing (-0.22 EPA per corresponding play). Treat the rank as provisional.
- **Structural Vulnerability:** Weaker attack vector is passing (-0.48 EPA per corresponding play); protection, game script and opponent strength require separate verification.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.26 (1/32)** | EPA/pass allowed **-0.50 (1/32)** | EPA/rush allowed **-0.04 (20/32)** | Provider success allowed **42.73%**; Weeks 1–2. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **UNVERIFIED** | No-blitz pressure **UNVERIFIED** | Sack conversion **UNVERIFIED**.
- **Run Defense:** Rush stuff rate **UNVERIFIED** | Yards before contact allowed **UNVERIFIED**.
- **Defensive Funnel Read:** Rushing has the higher allowed EPA (-0.04); provisional relative funnel only, with no opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published two-game season table; individual exposure windows may differ):** Target share and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Routes run are shown to retain denominator context.

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| DK Metcalf | WR | 25.68% | UNVERIFIED | 0.76 | UNVERIFIED | 88 routes run; provider share exposure may differ by games played |
| Roman Wilson | WR | 16.22% | UNVERIFIED | 0.78 | UNVERIFIED | 69 routes run; provider share exposure may differ by games played |
| Pat Freiermuth | TE | 13.51% | UNVERIFIED | 1.26 | UNVERIFIED | 62 routes run; provider share exposure may differ by games played |
| Michael Pittman | WR | UNVERIFIED two-game share (provider 8.11%; implied target denominator 37 vs team mode 74) | UNVERIFIED | 1.49 | UNVERIFIED | 39 routes; provider exposure window differs |

- **Trench & Injury Status (Week 3 final report; NFL article updated September 27):** OL: G Gennings Dunker OUT (knee); defense: CB Jamel Dean QUESTIONABLE (ankle), CB Joey Porter Jr. QUESTIONABLE (conditioning); other: RB Rico Dowdle OUT, RB Jaylen Warren and WR Michael Pittman QUESTIONABLE. [NFL Week 3 injury report](https://amp.nfl.com/news/nfl-week-3-injury-report-player-statuses-for-all-16-games). These are pregame designations, not game-day inactives or a complete IR list.

### 5. Week 3 Matchup Indicators & Falsifiers (vs. Cincinnati Bengals)

- **Primary Matchup Advantage:** Pittsburgh Steelers pass defense (-0.50 allowed EPA/pass) against Cincinnati Bengals passing (-0.06 EPA/pass). This is the strongest signed two-game vector contrast available, a hypothesis rather than a priced edge.
- **Primary Matchup Risk:** Pittsburgh Steelers passing (-0.48 EPA/pass) against Cincinnati Bengals pass defense (-0.21 allowed EPA/pass). This is the weakest signed contrast and requires game-script/personnel adjustment.
- **Active Falsifiers:** If Cincinnati Bengals produces >0.00 Week 3 EPA/pass on at least 20 pass plays, the proposed pass-defense lever fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: PROE, motion, situation-neutral pace, coverage and four-man rush splits, fresh cumulative pressure allowed/generated and rush-stuff rates, route shares and 20+ receptions, game-day inactive/participation confirmation and IR/depth-chart completeness, opponent-adjusted rates and two-game shrinkage, current market price and devigged comparison, calibration, and game-day weather where relevant. Apply league priors and variance shrinkage for UNVERIFIED inputs; do not block pricing or analysis.
