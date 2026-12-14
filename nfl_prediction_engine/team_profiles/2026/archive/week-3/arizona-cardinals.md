## Arizona Cardinals — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-09-23 14:31 UTC / 2026-09-23 10:31 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–2 (Record: 1–1).
- **Next Opponent:** Week 3 at San Francisco 49ers; Sun Sep 27, 2026, 4:05 p.m. ET; Levi's Stadium, Santa Clara, CA. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-3); [venue list](https://nflschedules.com/weeks/2026/week-3/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [NFL standings](https://www.nfl.com/standings/league/2026/reg) and [Week 2 results](https://www.nfl.com/scores/2026/week-2).
- **Provider Data Timestamps:** SumerSports team/personnel pages: 09-22-2026 04:37 AM EST (provider label); QB/WR/TE pages: 09-23-2026 05:22 AM EST. Week 2 Monday result is included in both team tables. NFL Week 3 final injury-status article updated September 27, 2026; profile review addendum September 28, 2026.
- **Reliability & Extraction Flags:** SumerSports EPA is offense-signed; lower defensive EPA allowed is better. EPA/pass and EPA/rush ranks below are Python-sorted from published two-decimal values (ties shared); provider EPA/play table order was checked. Published total offensive EPA divided by the personnel-page play count reconciles with rounded EPA/play for this team; rounding tolerance 0.011 EPA/play. Provider success is not KBA 04 down/distance success. Personnel rows were screened for denominator mismatch/sum over 100%; missing groups stay UNVERIFIED. Sharp pressure tables retrieved earlier in the project were stale after Week 1. Sharp-versus-Sumer defensive EPA sign reconciliation for the same two-game window is UNVERIFIED; no blending. Four-man rush, PROE, motion, no-blitz pressure, route share and explosive receptions lack a verified current series.

### 0. Weekly Matchup & Falsifier Audit (Week 2)

- **Previous Matchup Result:** Seattle Seahawks 31, Arizona Cardinals 7. Two games remain noise dominated; 1–1 is an outcome, while -0.09 offensive and -0.05 allowed EPA/play are provisional process reads.
- **Best Feature Hypothesis:** the projected run-front/pressure advantage did not contain Seattle; Arizona allowed 31 and its two-game pass EPA allowed reached +0.16. **Verdict: Falsified.**
- **Worst Feature Hypothesis:** the prior file flagged Marvin Harrison Jr.'s low usage. **Verdict: Confirmed.** He had zero Week 2 catches and one catch for 33 yards through two games, per the Cardinals; an exact two-game target share was not retrievable from the saved SumerSports leaderboard. [Cardinals report](https://www.azcardinals.com/news/marvin-harrison-jr-knows-noise-expectations-but-sticks-to-process).
- **Falsifiers Triggered:** No numeric prior falsifier was specified; the expected defensive hold failed.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Mike LaFleur / Nathaniel Hackett / Nick Rallis (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 119 charted plays):** 11: 62.18% | 12: 8.40% | 13: 15.13%. Denominator and sum checks passed for shown rows. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **UNVERIFIED** | Situation-neutral seconds/play **UNVERIFIED**.
- **Defensive Base & Tendencies:** Nominal front **UNVERIFIED** | Blitz **UNVERIFIED** | Man **UNVERIFIED** | Zone **UNVERIFIED** | Four-man rush **UNVERIFIED**.

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.09 (T-19/32)** | EPA/pass **-0.04 (18/32)** | EPA/rush **-0.16 (T-21/32)** | Provider success **40.34%**; Weeks 1–2. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Jacoby Brissett: EPA/play **-0.03** (75 QB plays), completion **67.69%**, aDOT **6.02**, time to throw **2.49 s**, scramble rate **2.86%**. Pressure allowed **UNVERIFIED**; no-blitz pressure allowed **UNVERIFIED**. QB table lists plays, not a confirmed team dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/).
- **Rushing Vector:** Team EPA/rush **-0.16**; T. Allgeier: 22 carries, -0.23 EPA/rush, 31.82% provider success; rush stuff rate allowed **UNVERIFIED**. [SumerSports RB](https://sumersports.com/players/running-back/) (updated 09-23-2026 06:22 AM ET; abbreviated RB names as published).
- **Structural Strength:** Best available two-game attack vector is passing (-0.04 EPA per corresponding play). Treat the rank as provisional.
- **Structural Vulnerability:** Weaker attack vector is rushing (-0.16 EPA per corresponding play); protection, game script and opponent strength require separate verification.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.05 (17/32)** | EPA/pass allowed **+0.16 (23/32)** | EPA/rush allowed **-0.24 (T-6/32)** | Provider success allowed **42.37%**; Weeks 1–2. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **UNVERIFIED** | No-blitz pressure **UNVERIFIED** | Sack conversion **UNVERIFIED**.
- **Run Defense:** Rush stuff rate **UNVERIFIED** | Yards before contact allowed **UNVERIFIED**.
- **Defensive Funnel Read:** Passing has the higher allowed EPA (+0.16); provisional relative funnel only, with no opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published two-game season table; individual exposure windows may differ):** Target share and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Routes run are shown to retain denominator context.

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Trey McBride | TE | 36.51% | UNVERIFIED | 2.23 | UNVERIFIED | 61 routes run; provider share exposure may differ by games played |
| Michael Wilson | WR | 22.22% | UNVERIFIED | 1.10 | UNVERIFIED | 67 routes run; provider share exposure may differ by games played |
| Kendrick Bourne | WR | 17.46% | UNVERIFIED | 1.59 | UNVERIFIED | 54 routes run; provider share exposure may differ by games played |
| Marvin Harrison Jr. | WR | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | One catch for 33 yards through Week 2; absent from saved SumerSports receiver leaderboard; prior low-usage risk persists [Cardinals report](https://www.azcardinals.com/news/marvin-harrison-jr-knows-noise-expectations-but-sticks-to-process) |
| Marvin Harrison Jr. | WR | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | One catch for 33 yards through Week 2; absent from saved SumerSports receiver leaderboard; prior low-usage risk persists [Cardinals report](https://www.azcardinals.com/news/marvin-harrison-jr-knows-noise-expectations-but-sticks-to-process) |
| Marvin Harrison Jr. | WR | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | One catch for 33 yards through Week 2; absent from saved SumerSports receiver leaderboard; prior low-usage risk persists [Cardinals report](https://www.azcardinals.com/news/marvin-harrison-jr-knows-noise-expectations-but-sticks-to-process) |
| Marvin Harrison Jr. | WR | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | One catch for 33 yards through Week 2; absent from saved SumerSports receiver leaderboard; prior low-usage risk persists [Cardinals report](https://www.azcardinals.com/news/marvin-harrison-jr-knows-noise-expectations-but-sticks-to-process) |

- **Trench & Injury Status (Week 3 final report; NFL article updated September 27):** OL: no player listed; defense: S Dadrion Taylor-Demerson OUT (back), DL Roy Lopez QUESTIONABLE (groin), CB Max Melton QUESTIONABLE (toe). [NFL Week 3 injury report](https://amp.nfl.com/news/nfl-week-3-injury-report-player-statuses-for-all-16-games). These are pregame designations, not game-day inactives or a complete IR list.

### 5. Week 3 Matchup Indicators & Falsifiers (vs. San Francisco 49ers)

- **Primary Matchup Advantage:** Arizona Cardinals run defense (-0.24 allowed EPA/rush) against San Francisco 49ers rushing (+0.06 EPA/rush). This is the strongest signed two-game vector contrast available, a hypothesis rather than a priced edge.
- **Primary Matchup Risk:** Arizona Cardinals pass defense (+0.16 allowed EPA/pass) against San Francisco 49ers passing (+0.50 EPA/pass). This is the weakest signed contrast and requires game-script/personnel adjustment.
- **Active Falsifiers:** If San Francisco 49ers produces >0.00 Week 3 EPA/rush on at least 15 designed rushes, the proposed run-defense lever fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: PROE, motion, situation-neutral pace, coverage and four-man rush splits, fresh cumulative pressure allowed/generated and rush-stuff rates, route shares and 20+ receptions, game-day inactive/participation confirmation and IR/depth-chart completeness, opponent-adjusted rates and two-game shrinkage, current market price and devigged comparison, calibration, and game-day weather where relevant. Apply league priors and variance shrinkage for UNVERIFIED inputs; do not block pricing or analysis.
