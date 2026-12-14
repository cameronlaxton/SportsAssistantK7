## Green Bay Packers — Tactical & Metric Profile

- **Snapshot:** 2026-10-02 14:01 UTC / 10:01 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 1–2).
- **Next Opponent:** Week 4 at Tampa Bay Buccaneers; Sun Oct 4, 2026, 1:00 p.m. ET; Raymond James Stadium, Tampa, FL. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/gnb/2026_roster.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Lloyd individual page indexed Oct 2 without a provider update stamp; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice report Wednesday Sep 30 (as captured Oct 1). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Lloyd individual-page search index (retrieved Oct 2) shows 23 rushes, -0.38 EPA/rush and 39.13% success; an older direct-page cache still showed 19 rushes. The 23-rush figure reconciles with four [official Week 3 carries](https://www.packers.com/game-day/2026/reg-week3/packers-vs-falcons/), and -8.80 total EPA divided by 23 rounds to -0.38. Treat the cache difference as an extraction flag, not a new data point. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Atlanta Falcons 35 at Green Bay Packers 14. [NFL game center](https://www.nfl.com/games/falcons-at-packers-2026-reg-3). Sharp game box: 0.00 EPA/play, 40% success, 1 turnovers and 44% pressure allowed on 63 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Falsified — Atlanta produced +0.34 EPA/dropback and +0.31 EPA/designed run; Green Bay's cumulative pass EPA allowed moved to +0.08. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_ATL_GB).
- **Worst Feature Hypothesis:** Confirmed — Green Bay's designed runs were -0.30 EPA/run; cumulative EPA/rush is -0.41 (32/32). [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_ATL_GB).
- **Falsifiers Triggered:** Triggered on the nflfastR dropback proxy: Atlanta was +0.34 EPA/dropback and Michael Penix had 25 official pass attempts. Exact Sumer single-game EPA/pass is UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Matt LaFleur / Adam Stenavich / Jonathan Gannon (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 180 charted plays):** 11 personnel 61.67% | 12 personnel 25.56% | 13 personnel 10.56%. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE UNVERIFIED | Motion rate 42.8% (Sharp) | Situation-neutral seconds/play UNVERIFIED; Sharp neutral play clock used 32.86 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz rate 30.1% | Man rate 11.6% | Zone rate 79.4% | Four-man rush UNVERIFIED. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/gnb/2026_roster.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play -0.15 (T-25/32) | EPA/pass -0.05 (20/32) | EPA/rush -0.41 (32/32) | provider success 37.78% (28/32); Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Jordan Love: EPA/QB play -0.08 (134 provider QB plays), completion 52.42%, aDOT 8.97 yd, TTT 2.40 s, scramble 0.00%. Team pressure allowed 44.7%; no-blitz pressure allowed 42.0% (Sharp line rates, not QB-specific). QB plays are Sumer provider plays, not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** MarShawn Lloyd: 23 carries, -0.38 EPA/rush, 39.13% provider success, from the current 2026 individual row; K. Johnson: 12 carries, -0.30 EPA/rush, 33.33% success. Team rush stuff rate allowed 20.8%, YBC created 0.9 yd per RB rush (Sharp). [Lloyd individual page](https://sumersports.com/players/e67ecb6/marshawn-lloyd/); [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Christian Watson (2.51 YPRR) and Matthew Golden (2.24) provide individual receiving production despite the negative team offensive EPA.
- **Structural Vulnerability:** League-worst -0.41 EPA/rush, 44.7% pressure allowed and Love's -0.08 EPA/QB play show an offense under stress.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed +0.02 (T-22/32) | EPA/pass allowed +0.08 (T-21/32) | EPA/rush allowed -0.05 (18/32) | provider success allowed 46.23% (22/32); Weeks 1–3. Defensive ranks are lower-is-better. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated 31.7% | no-blitz pressure 28.8% (Sharp) | Sack conversion **25.93%** (PFR: 7 sacks / 27 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate 25.8% | yards before contact allowed 0.4 per RB rush (Sharp). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Pass is the weaker allowed vector. This is a provisional relative funnel, not opponent adjusted.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (three-game cumulative provider rows):** Target share, routes run and YPRR are shown where captured; route share and explosive receptions are UNVERIFIED for every row. [SumerSports WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Christian Watson | WR | 24.17% | UNVERIFIED | 2.51 | UNVERIFIED | 113 routes run; three-game provider row |
| Matthew Golden | WR | 25.00% | UNVERIFIED | 2.24 | UNVERIFIED | 113 routes run; three-game provider row |
| Tucker Kraft | TE | 14.17% | UNVERIFIED | 1.16 | UNVERIFIED | 91 routes run; three-game provider row |

- **Trench & Injury Status (Wednesday Sep 30 NFL practice report):** [Official report](https://www.nfl.com/injuries/).
- **Offensive Line (LT–RT):** G Aaron Banks DNP and G/C Jacob Monk DNP Wednesday; complete LT–RT starter health UNVERIFIED.
- **Front Seven / Secondary and Skill Positions:** DT Karl Brooks DNP, DT Anthony Campbell DNP, DT Warren Brinson LP, LB Edgerrin Cooper LP and EDGE Lukas Van Ness LP. Practice participation is not a final Sunday designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at Tampa Bay Buccaneers)

- **Opponent Three-Game Vector:** Tampa Bay Buccaneers offense -0.23 EPA/play (32/32), pass -0.33 (31/32), rush -0.06 (T-13/32); defense allows -0.14 EPA/play (T-5/32), pass -0.08 (13/32), rush -0.22 (4/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** Green Bay's pass defense (+0.08 EPA/pass allowed) faces Tampa's -0.33 EPA/pass offense; this is only a relative advantage and depends on the Week 4 quarterback.
- **Primary Matchup Risk:** Green Bay's -0.41 EPA/rush faces Tampa's -0.22 EPA/rush allowed (4/32); the Packers also allow 44.7% pressure against a Bucs defense generating 28.0%.
- **Active Falsifiers:** Falsify the pass-defense lever if Tampa exceeds +0.00 EPA/dropback on at least 25 Week 4 dropbacks; falsify the rushing-risk read if Green Bay exceeds +0.05 EPA/designed run on at least 15. Use the same game-level provider definition when scoring.
- **Uncertainty & Gating Flags:** Three-game rates are provisional and not opponent adjusted; Sunday inactives and final injury designations, confirmed QB starter where applicable, exact target route share and 20+ catches, PROE, market price, weather and calibrated projection remain UNVERIFIED. Use league priors and wider variance for missing secondary inputs before any KBA pricing decision.
