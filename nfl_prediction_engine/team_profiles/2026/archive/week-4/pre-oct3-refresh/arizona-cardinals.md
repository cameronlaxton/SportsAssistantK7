## Arizona Cardinals — Tactical & Metric Profile

- **Snapshot:** 2026-10-01 21:16 UTC / 17:16 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 1–2).
- **Next Opponent:** Week 4 at New York Giants; Sun Oct 4, 2026, 1:00 p.m. ET; MetLife Stadium, East Rutherford, NJ. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/crd/2026_trades.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice report Wednesday Sep 30 (as captured Oct 1). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Arizona Cardinals 30 at San Francisco 49ers 36. [NFL game center](https://www.nfl.com/games/cardinals-at-49ers-2026-reg-3). Sharp game box: +0.12 EPA/play, 55% success, 0 turnovers and 21% pressure allowed on 80 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Confirmed — San Francisco managed -0.06 EPA/designed run; Arizona's three-game run EPA allowed is -0.18. The run-side process held despite 36 points conceded. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_ARI_SF).
- **Worst Feature Hypothesis:** Confirmed — San Francisco produced +0.90 EPA/dropback; Arizona's cumulative pass EPA allowed deteriorated to +0.37, ranked T-30/32. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_ARI_SF).
- **Falsifiers Triggered:** No. The required >0.00 San Francisco EPA/designed run condition missed (-0.06); the exact Sumer single-game EPA/rush and designed-run count are UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Mike LaFleur / Nathaniel Hackett / Nick Rallis (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 200 charted plays):** 11 personnel 61% | 12 personnel 11.50% | 13 personnel 17.50%. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE UNVERIFIED | Motion rate 59.5% (Sharp) | Situation-neutral seconds/play UNVERIFIED; Sharp neutral play clock used 32.61 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz rate 22.2% | Man rate 10.7% | Zone rate 78.6% | Four-man rush UNVERIFIED. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/crd/2026_trades.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play +0.00 (T-13/32) | EPA/pass +0.04 (14/32) | EPA/rush -0.07 (15/32) | provider success 45.27% (14/32); Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Jacoby Brissett: EPA/QB play +0.06 (134 provider QB plays), completion 70.34%, aDOT 6.11 yd, TTT 2.51 s, scramble 1.60%. Team pressure allowed 28.5%; no-blitz pressure allowed 26.3% (Sharp line rates, not QB-specific). QB plays are Sumer provider plays, not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** J. Love: 41 carries, -0.01 EPA/rush, 48.78% provider success; team rush stuff rate allowed 17.3%, YBC created 1.0 yd per RB rush (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The offense's strongest three-game split is passing (+0.04 EPA/pass), with Trey McBride at 29.82% target share.
- **Structural Vulnerability:** Rushing remains -0.07 EPA/rush; Marvin Harrison Jr. has only 7.89% target share across 110 provider routes, so the apparent receiving depth has not been realized.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed +0.10 (28/32) | EPA/pass allowed +0.37 (T-30/32) | EPA/rush allowed -0.18 (T-6/32) | provider success allowed 45.83% (21/32); Weeks 1–3. Defensive ranks are lower-is-better. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated 31.9% | no-blitz pressure 29.6% (Sharp) | Sack conversion **20.00%** (PFR: 4 sacks / 20 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate 19.3% | yards before contact allowed 1.1 per RB rush (Sharp). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Pass is the weaker allowed vector. This is a provisional relative funnel, not opponent adjusted.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (three-game cumulative provider rows):** Target share, routes run and YPRR are shown where captured; route share and explosive receptions are UNVERIFIED for every row. [SumerSports WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Trey McBride | TE | 29.82% | UNVERIFIED | 1.90 | UNVERIFIED | 111 routes run; three-game provider row |
| Michael Wilson | WR | 27.19% | UNVERIFIED | 1.36 | UNVERIFIED | 120 routes run; three-game provider row |
| Marvin Harrison Jr. | WR | 7.89% | UNVERIFIED | 0.66 | UNVERIFIED | 110 routes run; Low three-game target share; role needs another sample |

- **Trench & Injury Status (Wednesday Sep 30 NFL practice report):** [Official report](https://www.nfl.com/injuries/).
- **Offensive Line (LT–RT):** C Hjalte Froholdt LP; G Isaac Seumalo DNP (reason not resolved in NFL table). Full LT–RT starters UNVERIFIED.
- **Front Seven / Secondary and Skill Positions:** S Budda Baker DNP; S Dadrion Taylor-Demerson DNP; DT Roy Lopez LP; DT Walter Nolen III LP; LB Mack Wilson Sr LP; EDGE Josh Sweat DNP. Practice participation is not a final Sunday designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at New York Giants)

- **Opponent Three-Game Vector:** New York Giants offense -0.08 EPA/play (T-18/32), pass -0.03 (18/32), rush -0.12 (T-23/32); defense allows +0.08 EPA/play (27/32), pass +0.19 (29/32), rush -0.10 (T-13/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** Arizona's +0.04 EPA/pass offense and McBride's 29.82% target share can attack the Giants' +0.19 EPA/pass allowed (29/32).
- **Primary Matchup Risk:** Arizona allows +0.37 EPA/pass and generates only 31.9% pressure; the Giants' passing is near neutral at -0.03 EPA/pass, so even a modest efficiency gain could undo the offensive matchup.
- **Active Falsifiers:** Falsify the passing advantage if Arizona is at or below 0.00 EPA/dropback on at least 25 Week 4 dropbacks; separately downgrade the defensive risk if New York stays at or below -0.10 EPA/dropback on at least 25. Use the same game-level provider definition when scoring.
- **Uncertainty & Gating Flags:** Three-game rates are provisional and not opponent adjusted; Sunday inactives and final injury designations, confirmed QB starter where applicable, exact target route share and 20+ catches, PROE, market price, weather and calibrated projection remain UNVERIFIED. Use league priors and wider variance for missing secondary inputs before any KBA pricing decision.
