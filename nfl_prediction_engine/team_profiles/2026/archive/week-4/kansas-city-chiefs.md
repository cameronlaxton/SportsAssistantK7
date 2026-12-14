## Kansas City Chiefs — Tactical & Metric Profile

- **Snapshot:** Reverified 2026-10-03 16:04 UTC (Indianapolis EDT = UTC−4).
- **Sample Window:** 2026 Regular Season Weeks 1–3 (Record: 3–0).
- **Next Opponent:** Week 4 at Las Vegas Raiders; Sun Oct 4, 2026, 4:25 p.m. ET; Allegiant Stadium, Paradise, NV. [NFL game center](https://www.nfl.com/games/chiefs-at-raiders-2026-reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/); [official NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4). [PFR nominal alignment](https://www.pro-football-reference.com/teams/kan/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); Sumer QB/TE 2026-10-01 03:47 AM EST and WR/RB 04:47 AM ET; Sharp pages dated 2026-09-29 around 10:47 AM EDT; NFL practice/game report refreshed Oct 3, 2026. Sources are through completed Week 3. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer offense EPA is offense-signed; defensive EPA is *allowed* and lower is better. All EPA and success ranks are Python sorted from published rounded values, with shared ties; EPA/play is reconciled to total EPA / Sumer personnel-page play count. Sharp pressure/personnel/coverage use distinct denominators and are never averaged with Sumer EPA. Week 3 audit rates are nflverse-derived game EPA/dropback or designed-run values, not Sumer pass/rush EPA; exact cross-provider equality is UNVERIFIED. Provider target shares use active-game denominators. Route share is not supplied by the current free feeds; individual 20+ catches are now reconciled from PFR and nflverse. Any Sharp–Sumer defensive EPA sign conflict is UNVERIFIED; no blend. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.
- **October 3 Verification:** PROE, neutral game-clock tempo, receiving explosions and team dropback counts calculated from a fresh nflverse download; four-man rush from FTN Data via nflverse; current staff, depth charts and NFL report saved locally. [Method, source limitations and checks](sources/OCT3-VERIFICATION.md).

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Kansas City Chiefs 24, Miami Dolphins 10. One Chiefs and two Dolphins turnover plays affected the 24–10 margin; +0.14 Week 3 EPA/play is a better process read than 3–0 alone. [NFL score](https://www.nfl.com/scores/2026/week-3); [game EPA review](https://perthirtysix.com/nfl/reviews/2026_03_KC_MIA).
- **Best Feature Hypothesis:** Chiefs passing into Miami’s soft pass defense: **Confirmed**. Week 3 +0.49 EPA/dropback and 6.8 yards/play supported the pass lever; the season pass vector rose to +0.19 EPA/pass. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_KC_MIA).
- **Worst Feature Hypothesis:** Chiefs rushing into Miami’s run defense: **Confirmed** as a constraint. Week 3 designed runs generated −0.23 EPA/play despite the 14-point win. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_KC_MIA).
- **Falsifiers Triggered:** No on the available dropback proxy (+0.49 EPA/dropback). The formal Sumer Week 3 EPA/pass and pass-play count are UNVERIFIED, so the exact stated trigger is inconclusive. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_KC_MIA).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Andy Reid / Eric Bieniemy / Steve Spagnuolo. Revalidated Oct 3 against the [official staff page](https://www.chiefs.com/team/coaches-roster/).
- **Personnel Groupings (Sharp sample: 189 charted plays):** 11: **54%** | 12: **30%** | 13: **10%**. Whole-percent rounded provider rows; no repeated-scrape personnel values used. [Sharp personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/).
- **Scheme Rates:** PROE **+3.75 percentage points** (nflfastR; 191 eligible plays) | Motion **56.7%** | Situation-neutral seconds/play **31.87 s** (custom game-clock filter; 91 intervals); Sharp neutral *play clock used* **32.11 s** (distinct clock measure). [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definition](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/). [Definitions and play-level evidence](sources/OCT3-VERIFICATION.md).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **29.6%** | Man **21.5%** | Zone **76.8%** | Sub-package **70.0%**. Coverage percentages are charted categories, not required to sum to 100. [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/kan/2026.htm). | Four-man rush **62.96%** (FTN: 68/108 charted defensive dropbacks; 0 uncharted/zero-rusher rows excluded). [FTN Data via nflverse](https://github.com/nflverse/nflverse-data/releases/tag/ftn_charting); separate from Sharp charting.

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **+0.12 (T-5/32)** | EPA/pass **+0.19 (9/32)** | EPA/rush **+0.03 (7/32)** | Provider success **50% (4/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Patrick Mahomes: EPA/QB play **+0.15** (112 QB plays), completion **68.37%**, aDOT **5.77 yd**, time to throw **2.46 s**, scramble rate **6.42%**. Team pressure allowed **30.3%**; no-blitz pressure allowed **29.6%**. QB plays include designed rushes and sacks; pressure is a Sharp *team* rate, not an individual QB split. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **+0.03**; Kenneth Walker **65 carries, +0.08 EPA/rush, 49.23% provider success** | Rush stuff rate allowed **16.9%**. [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Passing EPA/pass (+0.19) is the stronger three-game offense component. Treat the apparent edge as provisional at N=3.
- **Structural Vulnerability:** Rushing EPA/rush (+0.03) is weaker; 30.3% team pressure allowed and game-script/opponent mix remain separate checks.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.14 (T-5/32)** | EPA/pass allowed **-0.20 (T-2/32)** | EPA/rush allowed **-0.07 (17/32)** | Provider success allowed **35.59% (3/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **37.4%** | No-blitz pressure **28.0%** | Sack conversion **18.18%** (PFR: 4 sacks / 22 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **16.9%** | Yards before contact allowed per RB rush **0.9**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Rushing is the relatively softer vector (-0.07 EPA/rush allowed); this is a three-game, unadjusted comparison, not a settled funnel.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (Weeks 1–3 historical usage):** Target share, routes and YPRR retain their labeled provider definitions. Explosive counts are completed receptions of at least 20 yards, cross-checked between PFR and nflverse. Route share remains **UNVERIFIED**: no current all-player routes numerator is supplied by the public FTN feed. Historical usage is not a Week 4 availability claim. [Receiving audit](sources/oct3-refresh-evidence.json).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Travis Kelce | TE | 19.78% | UNVERIFIED | 2.54 | 2 | 91 routes |
| Rashee Rice | WR | 18.68% | UNVERIFIED | 2.07 | 3 | 92 routes; Oct 3: WR Rashee Rice: no game designation listed / FP |
| Xavier Worthy | WR | 16.48% | UNVERIFIED | 0.64 | 0 | individual player page; 99 routes |
| Tyquan Thornton | WR | 7.69% | UNVERIFIED | 1.42 | 2 | 76 routes |
| Kenneth Walker | RB | 19.78% | UNVERIFIED | UNVERIFIED | 1 | RB routes not published; route count UNVERIFIED |

- **Team Dropback Denominator:** **109** (W1: 33, W2: 51, W3: 25); pass attempts excluding sack-coded attempts + sacks + scrambles, valid regular-season plays, including spikes. Raw `pass == 1` counts and spike totals are saved separately; route-share denominators must match the route provider's eligibility rules. [Reconciliation](sources/OCT3-VERIFICATION.md).
- **Listed Offensive Line (Oct 3 depth-chart check):** LT Josh Simmons (OUT / DNP); LG Kingsley Suamataia (not listed on current NFL report); C Creed Humphrey (not listed on current NFL report); RG Trey Smith (not listed on current NFL report); RT Jaylon Moore (not listed on current NFL report). These are team-published depth-chart listings, not a confirmed starting five. [Team depth chart](https://www.chiefs.com/team/depth-chart).
- **Quarterback Availability:** First-listed QB: Patrick Mahomes; QB Patrick Mahomes: no game designation listed / FP. [Depth chart](https://www.chiefs.com/team/depth-chart); [NFL report](https://www.nfl.com/injuries/).
- **Trench & Injury Status (NFL report captured Oct 3):** T Josh Simmons: OUT / DNP.
- **Defense / Skill / Special Teams Report:** DE Felix Anudike-Uzomah: no game designation listed / FP; CB Jadon Canady: no game designation listed / FP; LB Jack Cochrane: no game designation listed / FP; S Chamarri Conner: no game designation listed / FP; DE Ashton Gillotte: no game designation listed / FP; DT Chris Jones: no game designation listed / FP; QB Patrick Mahomes: no game designation listed / FP; WR Rashee Rice: no game designation listed / FP; CB Christian Roland-Wallace: no game designation listed / FP; CB L'Jarius Sneed: no game designation listed / FP. [Official NFL report](https://www.nfl.com/injuries/). FP/LP/DNP describe practice only; a blank game-status field is not a confirmed active designation.

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at Las Vegas Raiders)

- **Primary Matchup Advantage:** Kansas City run defense has allowed −0.07 EPA/rush against a Raiders ground attack at −0.25 EPA/rush; forcing Cousins into predictable dropbacks is the clearest signed vector edge.
- **Primary Matchup Risk:** Las Vegas generates pressure on 42.5% of opponent dropbacks while Josh Simmons is OUT. KC has allowed 30.3% pressure so far, but the LT change can break that protection baseline.
- **Active Falsifiers:** If Las Vegas posts >0.00 EPA/designed run on at least 15 designed runs, the run-suppression lever fails.
- **Current Availability Adjustment (Oct 3):** Own QB: First-listed QB: Patrick Mahomes; QB Patrick Mahomes: no game designation listed / FP. Opponent QB: First-listed QB: Kirk Cousins; no current NFL report row; depth-chart listing is not confirmation of game-day availability. Historical efficiency levers require these personnel adjustments before projection.
- **Uncertainty & Gating Flags:** Three-game rates remain provisional and not opponent adjusted. UNVERIFIED: player route shares and any explicitly flagged routes/YPRR, exact provider-specific Week 3 falsifier inputs, final game-day actives, replacement QB confirmation where needed, current market/devigged prices and weather. FTN four-man rates use only charted rows; custom neutral game-clock tempo is not Sharp play-clock usage. Apply league priors and wider uncertainty to unavailable secondary inputs.
