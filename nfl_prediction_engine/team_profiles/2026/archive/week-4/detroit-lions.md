## Detroit Lions — Tactical & Metric Profile

- **Snapshot:** Reverified 2026-10-03 16:04 UTC (EDT = UTC−4). Sample Window: 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Week 4 at Carolina Panthers; Sun Oct 4, 2026, 8:20 p.m. ET; Bank of America Stadium, Charlotte, NC. [Official NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/); [NFL Week 4 injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/det/2026_opp_splits.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel pages 2026-09-29 08:25 AM EST (site label); Sumer QB/TE 2026-10-01 03:47 AM EST, WR/RB 04:47 AM ET; Sharp team tables published 2026-09-29 approximately 10:47 EDT; NFL practice/game report refreshed Oct 3 (supersedes the Sep 30 report). PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Three-game Sumer values and league ranks are Python checked from the 32 published rows; ties use rounded displayed values. Sumer defensive EPA is offense-signed (lower allowed is better); Sharp trench/coverage and separate Week 3 game values are not blended into Sumer EPA. Published player routes run are not route share. Route share remains UNVERIFIED; 20+ receiving counts, PROE and explicitly defined neutral game-clock tempo were verified Oct 3. Sharp neutral play-clock time is only a pace proxy. Three games and changing starters require shrinkage; no all-zero scheme row was accepted as a real zero. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.
- **October 3 Verification:** PROE, neutral game-clock tempo, receiving explosions and team dropback counts calculated from a fresh nflverse download; four-man rush from FTN Data via nflverse; current staff, depth charts and NFL report saved locally. [Method, source limitations and checks](sources/OCT3-VERIFICATION.md).

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** New York Jets 24 at Detroit Lions 31. [NFL game center](https://www.nfl.com/games/jets-at-lions-2026-reg-3). Sharp game box: +0.24 EPA/play, 65% success, 0 turnovers and 22% pressure allowed on 62 offensive plays; this is a game-only provider series, separate from Sumer cumulative rates. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Confirmed — the Jets were -0.28 EPA/designed run, though they still reached +0.24 EPA/dropback. This was a run-specific hold, not a complete defensive shutdown. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_NYJ_DET).
- **Worst Feature Hypothesis:** Falsified — Detroit produced +0.03 EPA/designed run against the Jets, above the predicted negative rushing bottleneck. [Week 3 nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_NYJ_DET).
- **Falsifiers Triggered:** No. The Jets' -0.28 EPA/designed run missed the stated >0.00 condition; exact Sumer single-game EPA/rush is UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Dan Campbell / Drew Petzing / Kelvin Sheppard. Revalidated Oct 3 against the [official staff page](https://www.detroitlions.com/team/coaches-roster/).
- **Personnel Groupings (Sample: 199 charted plays):** 11 personnel 58.79% | 12 personnel 23.12% | 13 personnel UNVERIFIED. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/). Missing groups are UNVERIFIED; listed rates were denominator checked, not forced to sum to 100%.
- **Scheme Rates:** PROE **+0.67 percentage points** (nflfastR; 197 eligible plays) | Motion rate 54.8% (Sharp) | Situation-neutral seconds/play **33.77 s** (custom game-clock filter; 73 intervals); Sharp neutral play clock used 31.46 s is a distinct proxy. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/) and [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/). [Definitions and play-level evidence](sources/OCT3-VERIFICATION.md).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz rate 31.3% | Man rate 15.7% | Zone rate 76.9% | Four-man rush **58.45%** (FTN: 83/142 charted defensive dropbacks; 2 uncharted/zero-rusher rows excluded). [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/) and [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/det/2026_opp_splits.htm). [FTN Data via nflverse](https://github.com/nflverse/nflverse-data/releases/tag/ftn_charting); separate from Sharp charting.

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

- **Primary Weapons (Weeks 1–3 historical usage):** Target share, routes and YPRR retain their labeled provider definitions. Explosive counts are completed receptions of at least 20 yards, cross-checked between PFR and nflverse. Route share remains **UNVERIFIED**: no current all-player routes numerator is supplied by the public FTN feed. Historical usage is not a Week 4 availability claim. [Receiving audit](sources/oct3-refresh-evidence.json).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Amon-Ra St. Brown | WR | 32.41% | UNVERIFIED | 2.05 | 4 | 111 routes run; three-game provider row |
| Jameson Williams | WR | 15.74% | UNVERIFIED | 1.15 | 2 | 110 routes run; three-game provider row |
| Sam LaPorta | TE | 17.59% | UNVERIFIED | 1.37 | 1 | 105 routes run; three-game provider row |

- **Team Dropback Denominator:** **121** (W1: 41, W2: 44, W3: 36); pass attempts excluding sack-coded attempts + sacks + scrambles, valid regular-season plays, including spikes. Raw `pass == 1` counts and spike totals are saved separately; route-share denominators must match the route provider's eligibility rules. [Reconciliation](sources/OCT3-VERIFICATION.md).
- **Listed Offensive Line (Oct 3 depth-chart check):** LT Penei Sewell (not listed on current NFL report); LG Christian Mahogany (not listed on current NFL report); C Juice Scruggs (not listed on current NFL report); RG Tate Ratledge (not listed on current NFL report); RT Blake Miller (not listed on current NFL report). These are team-published depth-chart listings, not a confirmed starting five. [Team depth chart](https://www.detroitlions.com/team/depth-chart).
- **Quarterback Availability:** First-listed QB: Jared Goff; no current NFL report row; depth-chart listing is not confirmation of game-day availability. [Depth chart](https://www.detroitlions.com/team/depth-chart); [NFL report](https://www.nfl.com/injuries/).
- **Trench & Injury Status (NFL report captured Oct 3):** G Ben Bartch: OUT / DNP.
- **Defense / Skill / Special Teams Report:** CB D.J. Reed: QUESTIONABLE / LP; DE D.J. Wonnum: no game designation listed / FP. [Official NFL report](https://www.nfl.com/injuries/). FP/LP/DNP describe practice only; a blank game-status field is not a confirmed active designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at Carolina Panthers)

- **Opponent Three-Game Vector:** Carolina Panthers offense +0.01 EPA/play (T-11/32), pass +0.07 (13/32), rush -0.12 (T-23/32); defense allows -0.06 EPA/play (T-13/32), pass -0.13 (T-9/32), rush +0.01 (T-26/32). [Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
- **Primary Matchup Advantage:** Detroit generates 39.5% defensive pressure against Carolina protection allowing 47.7% pressure, a clear trench mismatch.
- **Primary Matchup Risk:** Carolina's passing is +0.07 EPA/pass against Detroit's +0.16 EPA/pass allowed; Detroit also allows +0.05 EPA/rush (30/32), leaving multiple ways to sustain drives.
- **Active Falsifiers:** Falsify the pass-rush lever if Detroit generates under 30% pressure on at least 25 Carolina dropbacks. Use the same game-level provider definition when scoring.
- **Current Availability Adjustment (Oct 3):** Own QB: First-listed QB: Jared Goff; no current NFL report row; depth-chart listing is not confirmation of game-day availability. Opponent QB: First-listed QB: Bryce Young; QB Bryce Young: no game designation listed / FP. Opponent skill players OUT: Xavier Legette (WR). Historical efficiency levers require these personnel adjustments before projection.
- **Uncertainty & Gating Flags:** Three-game rates remain provisional and not opponent adjusted. UNVERIFIED: player route shares and any explicitly flagged routes/YPRR, exact provider-specific Week 3 falsifier inputs, final game-day actives, replacement QB confirmation where needed, current market/devigged prices and weather. FTN four-man rates use only charted rows; custom neutral game-clock tempo is not Sharp play-clock usage. Apply league priors and wider uncertainty to unavailable secondary inputs.
