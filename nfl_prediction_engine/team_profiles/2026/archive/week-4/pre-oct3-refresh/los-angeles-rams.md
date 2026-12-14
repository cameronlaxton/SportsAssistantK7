## Los Angeles Rams — Tactical & Metric Profile

- **Snapshot:** 2026-10-01 21:16 UTC / 17:16 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 1–2).
- **Next Opponent:** Week 4 at Philadelphia Eagles; Sun Oct 4, 2026, 1:00 p.m. ET; Lincoln Financial Field, Philadelphia, PA. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/ram/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice report Wednesday Sep 30 (as captured Oct 1). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Los Angeles Rams 26 at Denver Broncos 30. [NFL game center](https://www.nfl.com/games/rams-at-broncos-2026-reg-3). Sharp game box: +0.01 EPA/play, 45% success, 2 turnovers and 36% pressure allowed on 80 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Confirmed — Denver was -0.09 EPA/dropback and the Rams' cumulative pass EPA allowed is -0.18 (T-4/32). [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_LA_DEN).
- **Worst Feature Hypothesis:** Confirmed directionally — Los Angeles managed only +0.02 EPA/dropback against Denver and committed two turnovers; cumulative passing slid to +0.01 EPA/pass. The turnover contribution prevents a clean pass-blocking attribution. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_LA_DEN).
- **Falsifiers Triggered:** No directional trigger: Denver's -0.09 EPA/dropback was below the >0.00 pass threshold. Exact Sumer Week 3 EPA/pass and the minimum-pass-play check are UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Sean McVay / Nate Scheelhaase / Chris Shula (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 199 charted plays):** 11 personnel 55.28% | 12 personnel UNVERIFIED | 13 personnel 42.21%. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE UNVERIFIED | Motion rate 60.3% (Sharp) | Situation-neutral seconds/play UNVERIFIED; Sharp neutral play clock used 31.98 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz rate 23.8% | Man rate 20.7% | Zone rate 72.6% | Four-man rush UNVERIFIED. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/ram/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play -0.03 (T-16/32) | EPA/pass +0.01 (T-16/32) | EPA/rush -0.08 (T-16/32) | provider success 47.24% (8/32); Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Matthew Stafford: EPA/QB play -0.04 (124 provider QB plays), completion 60.36%, aDOT 10.53 yd, TTT 2.63 s, scramble 2.52%. Team pressure allowed 38.3%; no-blitz pressure allowed 35.7% (Sharp line rates, not QB-specific). QB plays are Sumer provider plays, not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** K. Williams: 38 carries, +0.00 EPA/rush, 47.37% provider success; team rush stuff rate allowed 10.5%, YBC created 2.6 yd per RB rush (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Davante Adams has 3.41 YPRR and 27.36% target share; the line creates 2.6 yards before contact per RB rush.
- **Structural Vulnerability:** Offensive protection allows 38.3% pressure; Stafford has four interceptions over 124 provider QB plays.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed -0.11 (T-7/32) | EPA/pass allowed -0.18 (T-4/32) | EPA/rush allowed -0.01 (24/32) | provider success allowed 42.46% (11/32); Weeks 1–3. Defensive ranks are lower-is-better. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated 38.3% | no-blitz pressure 35.4% (Sharp) | Sack conversion **13.64%** (PFR: 3 sacks / 22 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate 10.5% | yards before contact allowed 1.5 per RB rush (Sharp). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Run is the weaker allowed vector. This is a provisional relative funnel, not opponent adjusted.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (three-game cumulative provider rows):** Target share, routes run and YPRR are shown where captured; route share and explosive receptions are UNVERIFIED for every row. [SumerSports WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/). PFR-marked target shares use player targets / summed team player targets across Weeks 1–3; player-game exposure is shown in each row.

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Davante Adams | WR | 27.36% | UNVERIFIED | 3.41 | UNVERIFIED | 105 routes run; DNP Wednesday |
| Konata Mumpfield | WR | 10.38% | UNVERIFIED | 1.36 | UNVERIFIED | 77 routes run; three-game provider row |
| Tyler Higbee | TE | 12.26% | UNVERIFIED | 1.32 | UNVERIFIED | 56 routes run; three-game provider row |
| Puka Nacua | WR | **8.49%** (PFR) | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED routes run; LP Wednesday; current Sumer row absent from capture; 9/106 team-player targets; 1 game played; [PFR team page](https://www.pro-football-reference.com/teams/ram/2026_advanced.htm) |

- **Trench & Injury Status (Wednesday Sep 30 NFL practice report):** [Official report](https://www.nfl.com/injuries/).
- **Offensive Line (LT–RT):** No Rams offensive lineman listed on Wednesday NFL report; complete LT–RT starter health UNVERIFIED.
- **Front Seven / Secondary and Skill Positions:** DT Aaron Donald DNP; CB Jaylen Watson DNP; S Kamren Kinchens LP; LB Nate Landman LP. TE Terrance Ferguson DNP, TE Colby Parkinson DNP and WR Davante Adams DNP affect pass options; WR Puka Nacua LP. Practice participation is not a final Sunday designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at Philadelphia Eagles)

- **Opponent Three-Game Vector:** Philadelphia Eagles offense -0.11 EPA/play (T-21/32), pass -0.19 (25/32), rush +0.00 (T-9/32); defense allows +0.02 EPA/play (T-22/32), pass +0.08 (T-21/32), rush -0.04 (T-19/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** Rams pass defense (-0.18 EPA/pass allowed) and 38.3% pressure face an Eagles pass offense at -0.19 EPA/pass and line allowing 41.5% pressure.
- **Primary Matchup Risk:** Rams run defense is only -0.01 EPA/rush allowed while Philadelphia is neutral at +0.00 EPA/rush; the Rams' own offense also allowed 38.3% pressure and has a thin receiver/TE practice list.
- **Active Falsifiers:** Falsify the pass-defense lever if Philadelphia exceeds +0.10 EPA/dropback on at least 25 Week 4 dropbacks. Use the same game-level provider definition when scoring.
- **Uncertainty & Gating Flags:** Three-game rates are provisional and not opponent adjusted; Sunday inactives and final injury designations, confirmed QB starter where applicable, exact target route share and 20+ catches, PROE, market price, weather and calibrated projection remain UNVERIFIED. Use league priors and wider variance for missing secondary inputs before any KBA pricing decision.
