## Seattle Seahawks — Tactical & Metric Profile

- **Snapshot:** 2026-10-01 21:16 UTC / 17:16 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Week 4 vs Los Angeles Chargers; Sun Oct 4, 2026, 4:25 p.m. ET; Lumen Field, Seattle, WA. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/sea/2026_roster.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice report Wednesday Sep 30 (as captured Oct 1). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Seattle Seahawks 31 at Washington Commanders 33. [NFL game center](https://www.nfl.com/games/seahawks-at-commanders-2026-reg-3). Sharp game box: -0.10 EPA/play, 53% success, 3 turnovers and 32% pressure allowed on 64 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Confirmed directionally — Seattle generated +0.14 EPA/dropback against Washington, while its three-game pass EPA is +0.22 (6/32). [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_SEA_WAS).
- **Worst Feature Hypothesis:** Confirmed — Seattle's Week 3 designed runs were -0.56 EPA/run and cumulative rush EPA is -0.24 (T-28/32). [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_SEA_WAS).
- **Falsifiers Triggered:** No. The stated ≤0.00 passing-failure condition missed (+0.14 EPA/dropback); exact Sumer Week 3 EPA/pass is UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Mike Macdonald / Brian Fleury / Aden Durde (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 179 charted plays):** 11 personnel 32.40% | 12 personnel 30.17% | 13 personnel UNVERIFIED. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE UNVERIFIED | Motion rate 57.5% (Sharp) | Situation-neutral seconds/play UNVERIFIED; Sharp neutral play clock used 33.74 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz rate 20.4% | Man rate 5.0% | Zone rate 89.4% | Four-man rush UNVERIFIED. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/sea/2026_roster.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play +0.02 (10/32) | EPA/pass +0.22 (6/32) | EPA/rush -0.24 (T-28/32) | provider success 46.93% (10/32); Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Sam Darnold: EPA/QB play +0.03 (49 provider QB plays), completion 68.09%, aDOT 6.78 yd, TTT 3.09 s, scramble 2.04%; Drew Lock: EPA/QB play +0.44 (52 provider QB plays), completion 72.92%, aDOT 7.63 yd, TTT 2.64 s, scramble 1.96%. Team pressure allowed 36.6%; no-blitz pressure allowed 27.9% (Sharp line rates, not QB-specific). QB plays are Sumer provider plays, not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** J. Price: 28 carries, -0.53 EPA/rush, 35.71% provider success; team rush stuff rate allowed 21.5%, YBC created 0.9 yd per RB rush (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Passing is +0.22 EPA/pass (6/32), led by Jaxon Smith-Njigba's 37.89% target share and 4.35 YPRR.
- **Structural Vulnerability:** Three Week 3 turnovers accompanied the two-point loss; the rush offense is -0.24 EPA/rush and the line allows 36.6% pressure.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed -0.21 (T-1/32) | EPA/pass allowed -0.16 (T-7/32) | EPA/rush allowed -0.26 (2/32) | provider success allowed 35.20% (2/32); Weeks 1–3. Defensive ranks are lower-is-better. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated 41.7% | no-blitz pressure 41.9% (Sharp) | Sack conversion **21.21%** (PFR: 7 sacks / 33 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate 24.4% | yards before contact allowed 0.2 per RB rush (Sharp). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Pass is the weaker allowed vector. This is a provisional relative funnel, not opponent adjusted.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (three-game cumulative provider rows):** Target share, routes run and YPRR are shown where captured; route share and explosive receptions are UNVERIFIED for every row. [SumerSports WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Jaxon Smith-Njigba | WR | 37.89% | UNVERIFIED | 4.35 | UNVERIFIED | 93 routes run; three-game provider row |
| A.J. Barner | TE | 12.63% | UNVERIFIED | 1.17 | UNVERIFIED | 77 routes run; three-game provider row |
| J. Price | RB | 7.37% | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED routes run; RB table: 28 rushes; route denominator unavailable |

- **Trench & Injury Status (Wednesday Sep 30 NFL practice report):** [Official report](https://www.nfl.com/injuries/).
- **Offensive Line (LT–RT):** G Grey Zabel LP; other LT–RT starter statuses UNVERIFIED.
- **Front Seven / Secondary and Skill Positions:** RB Jadarian Price LP and RB George Holani LP; S Julian Love LP, S Ty Okada DNP, DT Jarran Reed LP, DT Leonard Williams LP, S Nick Emmanwori FP. Practice participation is not a final Sunday designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 vs Los Angeles Chargers)

- **Opponent Three-Game Vector:** Los Angeles Chargers offense -0.20 EPA/play (T-29/32), pass -0.16 (T-23/32), rush -0.25 (T-30/32); defense allows -0.03 EPA/play (T-16/32), pass +0.07 (20/32), rush -0.14 (10/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** Seattle's 41.7% pressure generated meets Chargers protection allowing 44.2% pressure; Chargers offense is -0.20 EPA/play.
- **Primary Matchup Risk:** Seattle's -0.24 EPA/rush and 21.5% stuffed-rush rate face a Chargers run defense allowing -0.14 EPA/rush.
- **Active Falsifiers:** Falsify the pass-rush lever if Seattle generates under 30% pressure on at least 25 Chargers dropbacks; falsify the rushing-risk read if Seattle exceeds +0.05 EPA/designed run on at least 15 designed runs. Use the same game-level provider definition when scoring.
- **Uncertainty & Gating Flags:** Three-game rates are provisional and not opponent adjusted; Sunday inactives and final injury designations, confirmed QB starter where applicable, exact target route share and 20+ catches, PROE, market price, weather and calibrated projection remain UNVERIFIED. Use league priors and wider variance for missing secondary inputs before any KBA pricing decision.
