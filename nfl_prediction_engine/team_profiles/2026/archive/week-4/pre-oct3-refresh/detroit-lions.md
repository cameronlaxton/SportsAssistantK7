## Detroit Lions — Tactical & Metric Profile

- **Snapshot:** 2026-10-01 21:16 UTC / 17:16 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Week 4 at Carolina Panthers; Sun Oct 4, 2026, 8:20 p.m. ET; Bank of America Stadium, Charlotte, NC. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/det/2026_opp_splits.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice report Wednesday Sep 30 (as captured Oct 1). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** New York Jets 24 at Detroit Lions 31. [NFL game center](https://www.nfl.com/games/jets-at-lions-2026-reg-3). Sharp game box: +0.24 EPA/play, 65% success, 0 turnovers and 22% pressure allowed on 62 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Confirmed — the Jets were -0.28 EPA/designed run, though they still reached +0.24 EPA/dropback. This was a run-specific hold, not a complete defensive shutdown. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_NYJ_DET).
- **Worst Feature Hypothesis:** Falsified — Detroit produced +0.03 EPA/designed run against the Jets, above the predicted negative rushing bottleneck. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_NYJ_DET).
- **Falsifiers Triggered:** No. The Jets' -0.28 EPA/designed run missed the stated >0.00 condition; exact Sumer single-game EPA/rush is UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Dan Campbell / Drew Petzing / Kelvin Sheppard (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 199 charted plays):** 11 personnel 58.79% | 12 personnel 23.12% | 13 personnel UNVERIFIED. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE UNVERIFIED | Motion rate 54.8% (Sharp) | Situation-neutral seconds/play UNVERIFIED; Sharp neutral play clock used 31.46 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz rate 31.3% | Man rate 15.7% | Zone rate 76.9% | Four-man rush UNVERIFIED. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/det/2026_opp_splits.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play +0.11 (7/32) | EPA/pass +0.24 (4/32) | EPA/rush -0.08 (T-16/32) | provider success 51.76% (3/32); Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Jared Goff: EPA/QB play +0.18 (125 provider QB plays), completion 70.64%, aDOT 6.79 yd, TTT 2.69 s, scramble 4.13%. Team pressure allowed 33.1%; no-blitz pressure allowed 35.6% (Sharp line rates, not QB-specific). QB plays are Sumer provider plays, not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** J. Gibbs: 65 carries, -0.03 EPA/rush, 52.31% provider success; team rush stuff rate allowed 19.8%, YBC created 1.7 yd per RB rush (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Goff's +0.18 EPA/QB play and 70.64% completion underpin +0.24 team EPA/pass (4/32). Week 3 Detroit success was 65% in Sharp's game box.
- **Structural Vulnerability:** Rushing is -0.08 EPA/rush despite the Week 3 positive designed-run result; G Ben Bartch was DNP Wednesday.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed +0.12 (30/32) | EPA/pass allowed +0.16 (27/32) | EPA/rush allowed +0.05 (30/32) | provider success allowed 47.22% (24/32); Weeks 1–3. Defensive ranks are lower-is-better. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated 39.5% | no-blitz pressure 38.2% (Sharp) | Sack conversion **34.29%** (PFR: 12 sacks / 35 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate 18.2% | yards before contact allowed 2.3 per RB rush (Sharp). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Pass is the weaker allowed vector. This is a provisional relative funnel, not opponent adjusted.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (three-game cumulative provider rows):** Target share, routes run and YPRR are shown where captured; route share and explosive receptions are UNVERIFIED for every row. [SumerSports WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Amon-Ra St. Brown | WR | 32.41% | UNVERIFIED | 2.05 | UNVERIFIED | 111 routes run; three-game provider row |
| Jameson Williams | WR | 15.74% | UNVERIFIED | 1.15 | UNVERIFIED | 110 routes run; three-game provider row |
| Sam LaPorta | TE | 17.59% | UNVERIFIED | 1.37 | UNVERIFIED | 105 routes run; three-game provider row |

- **Trench & Injury Status (Wednesday Sep 30 NFL practice report):** [Official report](https://www.nfl.com/injuries/).
- **Offensive Line (LT–RT):** G Ben Bartch DNP Wednesday; complete LT–RT starter health UNVERIFIED.
- **Front Seven / Secondary and Skill Positions:** CB D.J. Reed LP and DE D.J. Wonnum DNP; other front-seven and secondary starter availability UNVERIFIED. Practice participation is not a final Sunday designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at Carolina Panthers)

- **Opponent Three-Game Vector:** Carolina Panthers offense +0.01 EPA/play (T-11/32), pass +0.07 (13/32), rush -0.12 (T-23/32); defense allows -0.06 EPA/play (T-13/32), pass -0.13 (T-9/32), rush +0.01 (T-26/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** Detroit generates 39.5% defensive pressure against Carolina protection allowing 47.7% pressure, a clear trench mismatch.
- **Primary Matchup Risk:** Carolina's passing is +0.07 EPA/pass against Detroit's +0.16 EPA/pass allowed; Detroit also allows +0.05 EPA/rush (30/32), leaving multiple ways to sustain drives.
- **Active Falsifiers:** Falsify the pass-rush lever if Detroit generates under 30% pressure on at least 25 Carolina dropbacks. Use the same game-level provider definition when scoring.
- **Uncertainty & Gating Flags:** Three-game rates are provisional and not opponent adjusted; Sunday inactives and final injury designations, confirmed QB starter where applicable, exact target route share and 20+ catches, PROE, market price, weather and calibrated projection remain UNVERIFIED. Use league priors and wider variance for missing secondary inputs before any KBA pricing decision.
