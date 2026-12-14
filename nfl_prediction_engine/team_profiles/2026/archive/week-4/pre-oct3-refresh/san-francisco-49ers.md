## San Francisco 49ers — Tactical & Metric Profile

- **Snapshot:** 2026-10-02 14:01 UTC / 10:01 Indianapolis EDT. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 3–0).
- **Next Opponent:** Week 4 vs Denver Broncos; Sun Oct 4, 2026, 4:25 p.m. ET; Levi's Stadium, Santa Clara, CA. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/sfo/2026_opp_splits.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Evans/Samuel individual pages retrieved Oct 2 without provider update stamps; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice report Wednesday Sep 30 (as captured Oct 1). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Arizona Cardinals 30 at San Francisco 49ers 36. [NFL game center](https://www.nfl.com/games/cardinals-at-49ers-2026-reg-3). Sharp game box: +0.49 EPA/play, 55% success, 0 turnovers and 21% pressure allowed on 49 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Confirmed — San Francisco generated +0.90 EPA/dropback against Arizona; cumulative EPA/pass is +0.60 (1/32). [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_ARI_SF).
- **Worst Feature Hypothesis:** Confirmed — the run game returned -0.06 EPA/designed run versus Arizona despite the victory; three-game rush EPA remains a modest +0.04. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_ARI_SF).
- **Falsifiers Triggered:** No. San Francisco's +0.90 EPA/dropback was above the stated ≤0.00 passing-failure condition. Exact Sumer Week 3 EPA/pass is UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Kyle Shanahan / Klay Kubiak / Raheem Morris (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 163 charted plays):** 11 personnel 32.52% | 12 personnel 14.72% | 13 personnel UNVERIFIED. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE UNVERIFIED | Motion rate 72.4% (Sharp) | Situation-neutral seconds/play UNVERIFIED; Sharp neutral play clock used 31.88 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz rate 24.5% | Man rate 9.8% | Zone rate 84.5% | Four-man rush UNVERIFIED. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/sfo/2026_opp_splits.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play +0.32 (1/32) | EPA/pass +0.60 (1/32) | EPA/rush +0.04 (6/32) | provider success 54.60% (1/32); Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Brock Purdy: EPA/QB play +0.61 (93 provider QB plays), completion 72.29%, aDOT 7.54 yd, TTT 2.88 s, scramble 6.74%. Team pressure allowed 25.8%; no-blitz pressure allowed 25.7% (Sharp line rates, not QB-specific). QB plays are Sumer provider plays, not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** C. McCaffrey: 35 carries, +0.04 EPA/rush, 51.43% provider success; team rush stuff rate allowed 9.1%, YBC created 1.9 yd per RB rush (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The passing offense leads the 32-team three-game table at +0.60 EPA/pass; team success is 54.60%.
- **Structural Vulnerability:** The rush offense is only +0.04 EPA/rush despite a 3–0 record, and LT Trent Williams was DNP Wednesday.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed -0.04 (15/32) | EPA/pass allowed -0.02 (T-16/32) | EPA/rush allowed -0.08 (T-15/32) | provider success allowed 44.62% (19/32); Weeks 1–3. Defensive ranks are lower-is-better. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated 33.0% | no-blitz pressure 33.3% (Sharp) | Sack conversion **21.43%** (PFR: 6 sacks / 28 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate 19.0% | yards before contact allowed 1.9 per RB rush (Sharp). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Pass is the weaker allowed vector. This is a provisional relative funnel, not opponent adjusted.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (three-game cumulative provider rows):** Target share, routes run and YPRR are shown where captured, including Evans and Samuel from their current 2026 individual pages (retrieved Oct 2). Route share and explosive receptions are UNVERIFIED for every row. [SumerSports WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| George Kittle | TE | 19.75% | UNVERIFIED | 3.05 | UNVERIFIED | 57 routes run; three-game provider row |
| Christian McCaffrey | RB | 20.99% | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED routes run; RB table gives target share; 35 rushes and 13 catches |
| [Mike Evans](https://sumersports.com/players/4ce7495/mike-evans/) | WR | 19.75% | UNVERIFIED | 2.45 | UNVERIFIED | 56 routes run; Week 4 DNP |
| [Deebo Samuel](https://sumersports.com/players/ac84236/deebo-samuel/) | WR | 13.58% | UNVERIFIED | 2.61 | UNVERIFIED | 61 routes run; three-game 2026 row |

- **Trench & Injury Status (Wednesday Sep 30 NFL practice report):** [Official report](https://www.nfl.com/injuries/).
- **Offensive Line (LT–RT):** LT Trent Williams DNP Wednesday; complete LT–RT starter health UNVERIFIED.
- **Front Seven / Secondary and Skill Positions:** DE Nick Bosa DNP; LB Dre Greenlaw DNP; DE Romello Height LP; DE Keion White DNP; DE Mykel Williams LP; DT James Thompson Jr. DNP. WR Mike Evans and RB Christian McCaffrey DNP. Practice participation is not a final Sunday designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 vs Denver Broncos)

- **Opponent Three-Game Vector:** Denver Broncos offense -0.14 EPA/play (24/32), pass -0.16 (T-23/32), rush -0.11 (T-21/32); defense allows -0.02 EPA/play (T-19/32), pass -0.13 (T-9/32), rush +0.13 (32/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** San Francisco's +0.04 EPA/rush faces Denver's league-worst +0.13 EPA/rush allowed (32/32).
- **Primary Matchup Risk:** Denver allows -0.13 EPA/pass and produces 40.0% pressure; Trent Williams was DNP, so the top-ranked 49ers passing vector may face a much harder protection test.
- **Active Falsifiers:** Falsify the rushing advantage if San Francisco has at or below -0.10 EPA/designed run on at least 15 Week 4 designed runs. Use the same game-level provider definition when scoring.
- **Uncertainty & Gating Flags:** Three-game rates are provisional and not opponent adjusted; Sunday inactives and final injury designations, confirmed QB starter where applicable, exact target route share and 20+ catches, PROE, market price, weather and calibrated projection remain UNVERIFIED. Use league priors and wider variance for missing secondary inputs before any KBA pricing decision.
