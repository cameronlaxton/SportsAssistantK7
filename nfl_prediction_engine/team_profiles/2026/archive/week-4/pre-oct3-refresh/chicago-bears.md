## Chicago Bears — Tactical & Metric Profile

- **Snapshot:** 2026-10-01 21:16 UTC / 17:16 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Week 4 vs New York Jets; Sun Oct 4, 2026, 1:00 p.m. ET; Soldier Field, Chicago, IL. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/chi/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice report Wednesday Sep 30 (as captured Oct 1). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Philadelphia Eagles 7 at Chicago Bears 27. [NFL game center](https://www.nfl.com/games/eagles-at-bears-2026-reg-3). Sharp game box: +0.03 EPA/play, 52% success, 0 turnovers and 26% pressure allowed on 67 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Falsified — Philadelphia produced +0.34 EPA/designed run; Chicago's cumulative rush EPA allowed moved to +0.03 (29/32). [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_PHI_CHI).
- **Worst Feature Hypothesis:** Falsified — Philadelphia was -0.63 EPA/dropback and committed three turnovers; Chicago's pass EPA allowed improved to -0.20 (T-2/32). [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_PHI_CHI).
- **Falsifiers Triggered:** Triggered on the nflfastR proxy: Philadelphia was +0.34 EPA/designed run and Saquon Barkley alone had 15 official rushes. The exact Sumer Week 3 EPA/rush remains UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Ben Johnson / Press Taylor / Dennis Allen (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 209 charted plays):** 11 personnel 48.33% | 12 personnel 32.54% | 13 personnel 17.22%. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE UNVERIFIED | Motion rate 45.0% (Sharp) | Situation-neutral seconds/play UNVERIFIED; Sharp neutral play clock used 31.81 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz rate 40.8% | Man rate 34.4% | Zone rate 59.4% | Four-man rush UNVERIFIED. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/chi/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play +0.07 (8/32) | EPA/pass +0.13 (11/32) | EPA/rush +0.02 (8/32) | provider success 45.45% (13/32); Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Case Keenum: EPA/QB play +0.08 (38 provider QB plays), completion 70.59%, aDOT 6.15 yd, TTT 2.26 s, scramble 2.86%; Caleb Williams: EPA/QB play +0.22 (75 provider QB plays), completion 65.45%, aDOT 7.73 yd, TTT 3.28 s, scramble 14.29%. Team pressure allowed 38.6%; no-blitz pressure allowed 27.8% (Sharp line rates, not QB-specific). QB plays are Sumer provider plays, not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** D. Swift: 54 carries, -0.06 EPA/rush, 40.74% provider success; team rush stuff rate allowed 14.6%, YBC created 1.4 yd per RB rush (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Passing is +0.13 EPA/pass (11/32), with Kalif Raymond at 2.68 YPRR and Luther Burden III at 1.86.
- **Structural Vulnerability:** The offensive line allows 38.6% pressure, and Caleb Williams' Wednesday DNP makes the Week 4 quarterback baseline uncertain.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed -0.10 (T-10/32) | EPA/pass allowed -0.20 (T-2/32) | EPA/rush allowed +0.03 (29/32) | provider success allowed 43.13% (13/32); Weeks 1–3. Defensive ranks are lower-is-better. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated 39.4% | no-blitz pressure 35.6% (Sharp) | Sack conversion **21.88%** (PFR: 7 sacks / 32 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate 14.5% | yards before contact allowed 2.4 per RB rush (Sharp). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Run is the weaker allowed vector. This is a provisional relative funnel, not opponent adjusted.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (three-game cumulative provider rows):** Target share, routes run and YPRR are shown where captured; route share and explosive receptions are UNVERIFIED for every row. [SumerSports WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Kalif Raymond | WR | 23.33% | UNVERIFIED | 2.68 | UNVERIFIED | 80 routes run; three-game provider row |
| Luther Burden III | WR | 25.56% | UNVERIFIED | 1.86 | UNVERIFIED | 84 routes run; three-game provider row |
| Colston Loveland | TE | 10.00% | UNVERIFIED | 0.38 | UNVERIFIED | 90 routes run; three-game provider row |
| Cole Kmet | TE | 5.56% | UNVERIFIED | 0.76 | UNVERIFIED | 46 routes run; three-game provider row |

- **Trench & Injury Status (Wednesday Sep 30 NFL practice report):** [Official report](https://www.nfl.com/injuries/).
- **Offensive Line (LT–RT):** G Jonah Jackson DNP and T Braxton Jones DNP Wednesday; full LT–RT health UNVERIFIED.
- **Front Seven / Secondary and Skill Positions:** QB Caleb Williams DNP; S Cam Lewis LP, LB Noah Sewell LP, DE Shemar Turner LP. Week 4 starting QB choice UNVERIFIED at this snapshot. Practice participation is not a final Sunday designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 vs New York Jets)

- **Opponent Three-Game Vector:** New York Jets offense +0.01 EPA/play (T-11/32), pass +0.21 (7/32), rush -0.24 (T-28/32); defense allows -0.06 EPA/play (T-13/32), pass -0.02 (T-16/32), rush -0.12 (12/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** Chicago's -0.20 EPA/pass allowed and 39.4% pressure face Jets protection allowing 34.7% pressure; the Jets' +0.21 pass EPA makes this a meaningful strength-on-strength test.
- **Primary Matchup Risk:** The Jets are +0.21 EPA/pass (7/32), while Chicago's run defense is +0.03 EPA/rush and Caleb Williams was DNP; a change of quarterback also changes the offensive prior.
- **Active Falsifiers:** Falsify Chicago's pass-defense lever if New York exceeds +0.10 EPA/dropback on at least 25 Week 4 dropbacks. Use the same game-level provider definition when scoring.
- **Uncertainty & Gating Flags:** Three-game rates are provisional and not opponent adjusted; Sunday inactives and final injury designations, confirmed QB starter where applicable, exact target route share and 20+ catches, PROE, market price, weather and calibrated projection remain UNVERIFIED. Use league priors and wider variance for missing secondary inputs before any KBA pricing decision.
