## Cleveland Browns — Tactical & Metric Profile

- **Snapshot:** Reverified 2026-10-03 16:04 UTC (Indianapolis EDT = UTC−4).
- **Sample Window:** 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Historical Week 4 fixture, already completed Oct 1; retained for baseline audit.  Week 4 vs Pittsburgh Steelers; Thu Oct 1, 2026, 8:15 p.m. ET; Huntington Bank Field, Cleveland, OH. [NFL game center](https://www.nfl.com/games/steelers-at-browns-2026-reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/); [official NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4). [PFR nominal alignment](https://www.pro-football-reference.com/teams/cle/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); Sumer QB/TE 2026-10-01 03:47 AM EST and WR/RB 04:47 AM ET; Sharp pages dated 2026-09-29 around 10:47 AM EDT; NFL practice/game report refreshed Oct 3, 2026. Sources are through completed Week 3. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer offense EPA is offense-signed; defensive EPA is *allowed* and lower is better. All EPA and success ranks are Python sorted from published rounded values, with shared ties; EPA/play is reconciled to total EPA / Sumer personnel-page play count. Sharp pressure/personnel/coverage use distinct denominators and are never averaged with Sumer EPA. Week 3 audit rates are nflverse-derived game EPA/dropback or designed-run values, not Sumer pass/rush EPA; exact cross-provider equality is UNVERIFIED. Provider target shares use active-game denominators. Route share is not supplied by the current free feeds; individual 20+ catches are now reconciled from PFR and nflverse. Any Sharp–Sumer defensive EPA sign conflict is UNVERIFIED; no blend. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator. PFR's live Cleveland/Pittsburgh defense row already includes the Oct 1 Week 4 game; Weeks 1–3 sack conversion remains UNVERIFIED.
- **October 3 Verification:** PROE, neutral game-clock tempo, receiving explosions and team dropback counts calculated from a fresh nflverse download; four-man rush from FTN Data via nflverse; current staff, depth charts and NFL report saved locally. [Method, source limitations and checks](sources/OCT3-VERIFICATION.md).

- **October 3 Game-State Note:** Week 4 Pittsburgh at Cleveland has finished (Cleveland 27, Pittsburgh 24); current records are CLE 3–1 and PIT 2–2. Sections 0–3 intentionally retain the common Weeks 1–3 baseline; Section 5 is a historical hypothesis, not an upcoming wager. [nflverse Week 4 result](https://github.com/nflverse/nflverse-data/releases/tag/pbp).

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Carolina Panthers 18, Cleveland Browns 21. Cleveland won 21–18 while generating −0.04 Week 3 EPA/play and only 36.1% offensive success. One Carolina turnover play and better starting field position helped; the 2–1 record is not an efficiency grade. [NFL score](https://www.nfl.com/scores/2026/week-3); [game EPA review](https://perthirtysix.com/nfl/reviews/2026_03_CAR_CLE).
- **Best Feature Hypothesis:** Browns run defense against Carolina’s weak rushing: **Confirmed**. Carolina designed runs produced −0.11 EPA/play; the Panthers also finished at −0.12 EPA/play overall. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CAR_CLE).
- **Worst Feature Hypothesis:** Browns pass defense against Carolina passing: **Falsified**. Carolina produced −0.12 EPA/dropback, though its 18 points kept the game close. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CAR_CLE).
- **Falsifiers Triggered:** No on the available designed-run proxy (Carolina −0.11 EPA/designed run). The formal Sumer Week 3 EPA/rush and rush count are UNVERIFIED, so the exact stated trigger is inconclusive. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CAR_CLE).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Todd Monken / Travis Switzer / Mike Rutenberg. Revalidated Oct 3 against the [official staff page](https://www.clevelandbrowns.com/team/coaches-roster/).
- **Personnel Groupings (Sharp sample: 163 charted plays):** 11: **66%** | 12: **15%** | 13: **0%**. Whole-percent rounded provider rows; no repeated-scrape personnel values used. [Sharp personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/).
- **Scheme Rates:** PROE **-0.43 percentage points** (nflfastR; 163 eligible plays) | Motion **55.1%** | Situation-neutral seconds/play **31.31 s** (custom game-clock filter; 49 intervals); Sharp neutral *play clock used* **32.05 s** (distinct clock measure). [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definition](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/). [Definitions and play-level evidence](sources/OCT3-VERIFICATION.md).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **25.2%** | Man **41.7%** | Zone **54.7%** | Sub-package **90.0%**. Coverage percentages are charted categories, not required to sum to 100. [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/cle/2026.htm). | Four-man rush **79.65%** (FTN: 90/113 charted defensive dropbacks; 1 uncharted/zero-rusher rows excluded). [FTN Data via nflverse](https://github.com/nflverse/nflverse-data/releases/tag/ftn_charting); separate from Sharp charting.

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.11 (T-21/32)** | EPA/pass **-0.04 (19/32)** | EPA/rush **-0.20 (27/32)** | Provider success **38.32% (27/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Deshaun Watson: EPA/QB play **0.00** (115 QB plays), completion **68.29%**, aDOT **6.20 yd**, time to throw **2.77 s**, scramble rate **10.78%**. Team pressure allowed **44.2%**; no-blitz pressure allowed **41.1%**. QB plays include designed rushes and sacks; pressure is a Sharp *team* rate, not an individual QB split. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.20**; Quinshon Judkins **42 carries, -0.37 EPA/rush, 21.43% provider success** | Rush stuff rate allowed **16.9%**. [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Passing EPA/pass (-0.04) is the stronger three-game offense component. It is still below zero, so this is only a relative strength.
- **Structural Vulnerability:** Rushing EPA/rush (-0.20) is weaker; 44.2% team pressure allowed and game-script/opponent mix remain separate checks.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.03 (T-16/32)** | EPA/pass allowed **-0.03 (15/32)** | EPA/rush allowed **-0.03 (T-22/32)** | Provider success allowed **43.75% (17/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **41.5%** | No-blitz pressure **36.4%** | Sack conversion **UNVERIFIED**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Run Defense:** Rush stuff rate **20.8%** | Yards before contact allowed per RB rush **1.3**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Rushing is the relatively softer vector (-0.03 EPA/rush allowed); this is a three-game, unadjusted comparison, not a settled funnel.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (Weeks 1–3 historical usage):** Target share, routes and YPRR retain their labeled provider definitions. Explosive counts are completed receptions of at least 20 yards, cross-checked between PFR and nflverse. Route share remains **UNVERIFIED**: no current all-player routes numerator is supplied by the public FTN feed. Historical usage is not a Week 4 availability claim. [Receiving audit](sources/oct3-refresh-evidence.json).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Denzel Boston | WR | 18.29% | UNVERIFIED | 2.01 | 3 | 97 routes |
| K.C. Concepcion | WR | 24.39% | UNVERIFIED | 0.99 | 1 | 81 routes |
| Harold Fannin | TE | 21.95% | UNVERIFIED | 1.47 | 1 | 86 routes |
| Quinshon Judkins | RB | 10.98% | UNVERIFIED | UNVERIFIED | 0 | RB routes not published; route count UNVERIFIED |

- **Team Dropback Denominator:** **103** (W1: 30, W2: 35, W3: 38); pass attempts excluding sack-coded attempts + sacks + scrambles, valid regular-season plays, including spikes. Raw `pass == 1` counts and spike totals are saved separately; route-share denominators must match the route provider's eligibility rules. [Reconciliation](sources/OCT3-VERIFICATION.md).
- **Listed Offensive Line (Oct 3 depth-chart check):** LT Spencer Fano (not listed on current NFL report); LG Zion Johnson (not listed on current NFL report); C Elgton Jenkins (OUT / DNP); RG Teven Jenkins (OUT / LP); RT Tytus Howard (no game designation / FP). These are team-published depth-chart listings, not a confirmed starting five. [Team depth chart](https://www.clevelandbrowns.com/team/depth-chart).
- **Quarterback Availability:** First-listed QB: Deshaun Watson; no current NFL report row; depth-chart listing is not confirmation of game-day availability. [Depth chart](https://www.clevelandbrowns.com/team/depth-chart); [NFL report](https://www.nfl.com/injuries/).
- **Trench & Injury Status (NFL report captured Oct 3):** T Tytus Howard: no game designation listed / FP; C Elgton Jenkins: OUT / DNP; G Teven Jenkins: OUT / LP.
- **Defense / Skill / Special Teams Report:** CB Tyson Campbell: no game designation listed / FP; S Grant Delpit: no game designation listed / FP; WR Tylan Wallace: OUT / DNP. [Official NFL report](https://www.nfl.com/injuries/). FP/LP/DNP describe practice only; a blank game-status field is not a confirmed active designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 vs Pittsburgh Steelers)

- **Primary Matchup Advantage:** Cleveland generates 41.5% pressure against a Pittsburgh offense allowing 37.1% pressure and posting −0.22 EPA/play. Disrupting Rodgers is the clearest process edge.
- **Primary Matchup Risk:** Browns pressure allowed is 44.2%, and both C Elgton Jenkins and G Teven Jenkins are OUT. Pittsburgh’s 36.6% pressure rate and 25.3% run stuff rate can compound Cleveland’s −0.20 rushing EPA/play.
- **Active Falsifiers:** If Cleveland generates <30% pressure on at least 20 Steelers dropbacks, the pressure advantage fails.
- **Current Availability Adjustment (Oct 3):** Own QB: First-listed QB: Deshaun Watson; no current NFL report row; depth-chart listing is not confirmation of game-day availability. Opponent QB: First-listed QB: Aaron Rodgers; no current NFL report row; depth-chart listing is not confirmation of game-day availability. Own skill players OUT: Tylan Wallace (WR). Opponent skill players OUT: Rico Dowdle (RB). Historical efficiency levers require these personnel adjustments before projection.
- **Uncertainty & Gating Flags:** Three-game rates remain provisional and not opponent adjusted. UNVERIFIED: player route shares and any explicitly flagged routes/YPRR, exact provider-specific Week 3 falsifier inputs, final game-day actives, replacement QB confirmation where needed, current market/devigged prices and weather. FTN four-man rates use only charted rows; custom neutral game-clock tempo is not Sharp play-clock usage. Apply league priors and wider uncertainty to unavailable secondary inputs.
