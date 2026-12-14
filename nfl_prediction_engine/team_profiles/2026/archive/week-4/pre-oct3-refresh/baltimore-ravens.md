## Baltimore Ravens — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-01 21:19 UTC / 2026-10-01 17:19 Indianapolis EDT.
- **Sample Window:** 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Week 4 vs Tennessee Titans; Sun Oct 4, 2026, 1:00 p.m. ET; M&T Bank Stadium, Baltimore, MD. [NFL game center](https://www.nfl.com/games/titans-at-ravens-2026-reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/); [official NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4). [PFR nominal alignment](https://www.pro-football-reference.com/teams/rav/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); Sumer QB/TE 2026-10-01 03:47 AM EST and WR/RB 04:47 AM ET; Sharp pages dated 2026-09-29 around 10:47 AM EDT; NFL practice report retrieved Oct 1, 2026. Sources are through completed Week 3. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer offense EPA is offense-signed; defensive EPA is *allowed* and lower is better. All EPA and success ranks are Python sorted from published rounded values, with shared ties; EPA/play is reconciled to total EPA / Sumer personnel-page play count. Sharp pressure/personnel/coverage use distinct denominators and are never averaged with Sumer EPA. Week 3 audit rates are nflverse-derived game EPA/dropback or designed-run values, not Sumer pass/rush EPA; exact cross-provider equality is UNVERIFIED. Provider target shares use active-game denominators. Route share and individual 20+ receptions are not published in the free tables. Any Sharp–Sumer defensive EPA sign conflict is UNVERIFIED; no blend. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Baltimore Ravens 34, Dallas Cowboys 31. The last-second field goal decided a 34–31 game; both offenses had positive Week 3 EPA/play. Baltimore’s three-game +0.14 offense and −0.03 defense are provisional, not proof from the 2–1 record. [NFL score](https://www.nfl.com/scores/2026/week-3); [game EPA review](https://perthirtysix.com/nfl/reviews/2026_03_BAL_DAL).
- **Best Feature Hypothesis:** Ravens passing against Dallas pass defense: **Confirmed**. Baltimore gained +0.57 EPA/dropback, with 10 explosive offensive plays in a 34-point game. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_BAL_DAL).
- **Worst Feature Hypothesis:** Ravens pass defense against Dallas passing: **Confirmed** as a risk. Dallas posted +0.15 EPA/dropback and 415 total yards, while the Ravens allowed 31 points. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_BAL_DAL).
- **Falsifiers Triggered:** No on the available dropback proxy (+0.57 EPA/dropback; 20 Jackson pass attempts). The formal Sumer Week 3 EPA/pass and pass-play count are UNVERIFIED, so the exact stated trigger is inconclusive. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_BAL_DAL).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Jesse Minter / Declan Doyle / Anthony Weaver (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sharp sample: 173 charted plays):** 11: **45%** | 12: **38%** | 13: **17%**. Whole-percent rounded provider rows; no repeated-scrape personnel values used. [Sharp personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **62.4%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral *play clock used* **33.41 s** (distinct clock measure). [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definition](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **33.1%** | Man **18.1%** | Zone **75.5%** | Sub-package **90.0%**. Coverage percentages are charted categories, not required to sum to 100. [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/rav/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **+0.14 (3/32)** | EPA/pass **+0.25 (T-2/32)** | EPA/rush **+0.05 (T-3/32)** | Provider success **54.49% (2/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Lamar Jackson: EPA/QB play **+0.26** (98 QB plays), completion **69.74%**, aDOT **10.42 yd**, time to throw **3.02 s**, scramble rate **10%**. Team pressure allowed **44.3%**; no-blitz pressure allowed **45.8%**. QB plays include designed rushes and sacks; pressure is a Sharp *team* rate, not an individual QB split. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **+0.05**; Derrick Henry **66 carries, -0.03 EPA/rush, 53.03% provider success** | Rush stuff rate allowed **14.9%**. [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Passing EPA/pass (+0.25) is the stronger three-game offense component. Treat the apparent edge as provisional at N=3.
- **Structural Vulnerability:** Rushing EPA/rush (+0.05) is weaker; 44.3% team pressure allowed and game-script/opponent mix remain separate checks.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.03 (T-16/32)** | EPA/pass allowed **-0.02 (T-16/32)** | EPA/rush allowed **-0.04 (T-19/32)** | Provider success allowed **43.62% (15/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **35.6%** | No-blitz pressure **27.8%** | Sack conversion **26.09%** (PFR: 6 sacks / 23 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **21.1%** | Yards before contact allowed per RB rush **1.6**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing is the relatively softer vector (-0.02 EPA/pass allowed); this is a three-game, unadjusted comparison, not a settled funnel.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (published season-to-date player rows; active-game exposure may differ):** Target share and YPRR come from Sumer. Route share and individual 20+ reception count remain UNVERIFIED; listed route counts preserve exposure context. [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Zay Flowers | WR | 27.27% | UNVERIFIED | 9.36 | UNVERIFIED | 25 listed routes/234 yards is unusually high (9.36 YPRR); exposure scope UNVERIFIED; 25 routes |
| Mark Andrews | TE | 24.66% | UNVERIFIED | 1.91 | UNVERIFIED | 64 routes |
| Rashod Bateman | WR | 17.81% | UNVERIFIED | 1.51 | UNVERIFIED | 83 routes |
| Derrick Henry | RB | 6.85% | UNVERIFIED | UNVERIFIED | UNVERIFIED | RB routes not published; route count UNVERIFIED |

- **Trench & Injury Status (Oct 1 Week 4 NFL report):** OL: C Jovaughn Gwyn and C Ethan Pocic DNP, G John Simpson LP, T Ronnie Stanley LP; defense: DT Calais Campbell and LB Trey Hendrickson DNP, CB Marlon Humphrey LP. Lamar Jackson and Zay Flowers LP. Final Sunday designations pending. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 vs Tennessee Titans)

- **Primary Matchup Advantage:** Baltimore’s +0.25 EPA/pass attacks Tennessee’s +0.11 pass EPA allowed; a healthy Jackson and pass protection could preserve this strong signed mismatch.
- **Primary Matchup Risk:** The Ravens have allowed 44.3% pressure while two centers are DNP and Stanley is LP. Tennessee’s +0.05 EPA/rush can also test Baltimore’s −0.04 run EPA allowed if the game stays close.
- **Active Falsifiers:** If Baltimore posts ≤0.00 EPA/dropback on at least 20 dropbacks, the pass-efficiency lever fails.
- **Uncertainty & Gating Flags:** Three-game rates require shrinkage and opponent adjustment. UNVERIFIED: PROE, exact neutral seconds/play, individual route shares and 20+ receptions, final Sunday game status where pending, individual QB pressure split, current market/devigged price, and weather. Use league priors and wider variance for missing secondary inputs; a profile alone is not a BET/PASS verdict.
