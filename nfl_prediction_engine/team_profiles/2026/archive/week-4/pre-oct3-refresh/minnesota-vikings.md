## Minnesota Vikings — Tactical & Metric Profile

- **Snapshot:** 2026-10-01 21:16 UTC / 17:16 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 3–0).
- **Next Opponent:** Week 4 vs Miami Dolphins; Sun Oct 4, 2026, 4:05 p.m. ET; U.S. Bank Stadium, Minneapolis, MN. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/min/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice report Wednesday Sep 30 (as captured Oct 1). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Minnesota Vikings 23 at Tampa Bay Buccaneers 16. [NFL game center](https://www.nfl.com/games/vikings-at-buccaneers-2026-reg-3). Sharp game box: -0.32 EPA/play, 24% success, 1 turnovers and 29% pressure allowed on 55 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Confirmed — Tampa was -0.23 EPA/dropback and Minnesota allows -0.18 EPA/pass through three games. The Bucs' quarterback situation limits generalization. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_MIN_TB).
- **Worst Feature Hypothesis:** Confirmed — Minnesota's designed runs were -0.20 EPA/run; cumulative rush EPA is -0.11. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_MIN_TB).
- **Falsifiers Triggered:** No. Tampa's -0.23 EPA/dropback missed the stated >0.00 passing condition; exact Sumer Week 3 EPA/pass is UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Kevin O'Connell / Wes Phillips / Brian Flores (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 167 charted plays):** 11 personnel 49.70% | 12 personnel 20.96% | 13 personnel UNVERIFIED. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE UNVERIFIED | Motion rate 57.5% (Sharp) | Situation-neutral seconds/play UNVERIFIED; Sharp neutral play clock used 35.46 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz rate 68.4% | Man rate 4.0% | Zone rate 86.1% | Four-man rush UNVERIFIED. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/min/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play -0.16 (27/32) | EPA/pass -0.22 (28/32) | EPA/rush -0.11 (T-21/32) | provider success 34.73% (31/32); Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Kyler Murray: EPA/QB play -0.35 (41 provider QB plays), completion 52.94%, aDOT 9.07 yd, TTT 2.52 s, scramble 9.76%; Carson Wentz: EPA/QB play -0.02 (53 provider QB plays), completion 58.97%, aDOT 7.97 yd, TTT 2.44 s, scramble 4.26%. Team pressure allowed 35.2%; no-blitz pressure allowed 35.8% (Sharp line rates, not QB-specific). QB plays are Sumer provider plays, not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** A. Jones: 52 carries, -0.12 EPA/rush, 38.46% provider success; team rush stuff rate allowed 17.1%, YBC created 1.2 yd per RB rush (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Justin Jefferson's 3.20 YPRR is the clearest individual receiving bright spot, although his 56-route exposure and Wednesday DNP limit confidence.
- **Structural Vulnerability:** Three-game offense is -0.16 EPA/play (27/32), with 34.73% provider success; Week 3 was -0.26 EPA/play in nflfastR despite the win.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed -0.21 (T-1/32) | EPA/pass allowed -0.18 (T-4/32) | EPA/rush allowed -0.25 (3/32) | provider success allowed 33.33% (1/32); Weeks 1–3. Defensive ranks are lower-is-better. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated 43.7% | no-blitz pressure 38.6% (Sharp) | Sack conversion **25.93%** (PFR: 14 sacks / 54 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate 19.2% | yards before contact allowed 0.7 per RB rush (Sharp). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Pass is the weaker allowed vector. This is a provisional relative funnel, not opponent adjusted.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (three-game cumulative provider rows):** Target share, routes run and YPRR are shown where captured; route share and explosive receptions are UNVERIFIED for every row. [SumerSports WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Justin Jefferson | WR | 25.37% | UNVERIFIED | 3.20 | UNVERIFIED | 56 routes run; DNP Wednesday; Week 3 exposure shortened by ankle issue |
| Jordan Addison | WR | 23.88% | UNVERIFIED | 1.50 | UNVERIFIED | 74 routes run; three-game provider row |
| T.J. Hockenson | TE | 19.40% | UNVERIFIED | 1.25 | UNVERIFIED | 61 routes run; three-game provider row |
| Jauan Jennings | WR | 6.25% | UNVERIFIED | 0.03 | UNVERIFIED | 38 routes run; three-game provider row |

- **Trench & Injury Status (Wednesday Sep 30 NFL practice report):** [Official report](https://www.nfl.com/injuries/).
- **Offensive Line (LT–RT):** No Minnesota offensive lineman listed on Wednesday NFL report; complete LT–RT starter health UNVERIFIED.
- **Front Seven / Secondary and Skill Positions:** WR Justin Jefferson DNP; CB Charles Demmings DNP; LB Blake Cashman LP; RB Aaron Jones LP. Week 4 Jefferson availability unresolved. Practice participation is not a final Sunday designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 vs Miami Dolphins)

- **Opponent Three-Game Vector:** Miami Dolphins offense -0.15 EPA/play (T-25/32), pass -0.14 (22/32), rush -0.17 (26/32); defense allows +0.11 EPA/play (29/32), pass +0.47 (32/32), rush -0.19 (5/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** Minnesota's -0.18 EPA/pass allowed and 43.7% pressure face Miami's -0.14 EPA/pass offense and 40.2% pressure allowed.
- **Primary Matchup Risk:** Miami allows a league-worst +0.47 EPA/pass, but Minnesota's offense is -0.22 EPA/pass and Kyler Murray is -0.35 EPA/QB play; Jefferson's DNP raises the chance the attractive defensive matchup is not converted.
- **Active Falsifiers:** Falsify the pass-defense lever if Miami exceeds +0.05 EPA/dropback on at least 25 Week 4 dropbacks; an offensive rebound requires Minnesota to exceed +0.00 EPA/dropback on at least 25. Use the same game-level provider definition when scoring.
- **Uncertainty & Gating Flags:** Three-game rates are provisional and not opponent adjusted; Sunday inactives and final injury designations, confirmed QB starter where applicable, exact target route share and 20+ catches, PROE, market price, weather and calibrated projection remain UNVERIFIED. Use league priors and wider variance for missing secondary inputs before any KBA pricing decision.
