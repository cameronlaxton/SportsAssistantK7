## Cincinnati Bengals — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-01 21:19 UTC / 2026-10-01 17:19 Indianapolis EDT.
- **Sample Window:** 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Week 4 vs Jacksonville Jaguars; Sun Oct 4, 2026, 1:00 p.m. ET; Paycor Stadium, Cincinnati, OH. [NFL game center](https://www.nfl.com/games/jaguars-at-bengals-2026-reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/); [official NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4). [PFR nominal alignment](https://www.pro-football-reference.com/teams/cin/2026_advanced.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); Sumer QB/TE 2026-10-01 03:47 AM EST and WR/RB 04:47 AM ET; Sharp pages dated 2026-09-29 around 10:47 AM EDT; NFL practice report retrieved Oct 1, 2026. Sources are through completed Week 3. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer offense EPA is offense-signed; defensive EPA is *allowed* and lower is better. All EPA and success ranks are Python sorted from published rounded values, with shared ties; EPA/play is reconciled to total EPA / Sumer personnel-page play count. Sharp pressure/personnel/coverage use distinct denominators and are never averaged with Sumer EPA. Week 3 audit rates are nflverse-derived game EPA/dropback or designed-run values, not Sumer pass/rush EPA; exact cross-provider equality is UNVERIFIED. Provider target shares use active-game denominators. Route share and individual 20+ receptions are not published in the free tables. Any Sharp–Sumer defensive EPA sign conflict is UNVERIFIED; no blend. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Cincinnati Bengals 27, Pittsburgh Steelers 30. Cincinnati lost 27–30 despite stronger Week 3 offense EPA/play (+0.28 vs Pittsburgh +0.20 in the game review). A late Burrow strip-sack and a muffed punt materially affected the result. [NFL score](https://www.nfl.com/scores/2026/week-3); [game EPA review](https://perthirtysix.com/nfl/reviews/2026_03_CIN_PIT).
- **Best Feature Hypothesis:** Bengals pass defense against Pittsburgh’s struggling pass offense: **Falsified**. Pittsburgh produced +0.24 EPA/dropback on 34 Rodgers attempts, 292 pass yards and three passing TDs. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CIN_PIT).
- **Worst Feature Hypothesis:** Bengals passing against Pittsburgh’s pass defense: **Falsified** as a predicted offensive constraint. Cincinnati generated +0.38 EPA/dropback on 37 Burrow attempts and +0.28 EPA/play overall. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CIN_PIT).
- **Falsifiers Triggered:** The dropback proxy supports a trigger (+0.24 Pittsburgh EPA/dropback; 34 Rodgers pass attempts). Formal status: **Inconclusive**, because the stated Sumer pass-only EPA and pass-play count are UNVERIFIED. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CIN_PIT).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Zac Taylor / Dan Pitcher / Al Golden (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sharp sample: 176 charted plays):** 11: **53%** | 12: **40%** | 13: **1%**. Whole-percent rounded provider rows; no repeated-scrape personnel values used. [Sharp personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **52.2%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral *play clock used* **34.11 s** (distinct clock measure). [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definition](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **15.2%** | Man **29.1%** | Zone **60.8%** | Sub-package **85.0%**. Coverage percentages are charted categories, not required to sum to 100. [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/cin/2026_advanced.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **+0.03 (9/32)** | EPA/pass **+0.11 (12/32)** | EPA/rush **-0.10 (20/32)** | Provider success **43.26% (15/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Joe Burrow: EPA/QB play **+0.10** (118 QB plays), completion **70.87%**, aDOT **6.45 yd**, time to throw **2.43 s**, scramble rate **2.65%**. Team pressure allowed **29.2%**; no-blitz pressure allowed **26.0%**. QB plays include designed rushes and sacks; pressure is a Sharp *team* rate, not an individual QB split. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.10**; Chase Brown **49 carries, -0.10 EPA/rush, 40.82% provider success** | Rush stuff rate allowed **16.7%**. [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Passing EPA/pass (+0.11) is the stronger three-game offense component. Treat the apparent edge as provisional at N=3.
- **Structural Vulnerability:** Rushing EPA/rush (-0.10) is weaker; 29.2% team pressure allowed and game-script/opponent mix remain separate checks.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.11 (T-7/32)** | EPA/pass allowed **-0.09 (12/32)** | EPA/rush allowed **-0.15 (9/32)** | Provider success allowed **42.33% (10/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **37.6%** | No-blitz pressure **33.9%** | Sack conversion **26.32%** (PFR: 10 sacks / 38 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **27.6%** | Yards before contact allowed per RB rush **1.3**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing is the relatively softer vector (-0.09 EPA/pass allowed); this is a three-game, unadjusted comparison, not a settled funnel.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (published season-to-date player rows; active-game exposure may differ):** Target share and YPRR come from Sumer. Route share and individual 20+ reception count remain UNVERIFIED; listed route counts preserve exposure context. [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Ja’Marr Chase | WR | 24.51% | UNVERIFIED | 1.67 | UNVERIFIED | 111 routes |
| Tee Higgins | WR | 22.55% | UNVERIFIED | 2.49 | UNVERIFIED | 98 routes |
| Mike Gesicki | TE | 9.80% | UNVERIFIED | 1.92 | UNVERIFIED | 60 routes |
| Chase Brown | RB | 12.75% | UNVERIFIED | UNVERIFIED | UNVERIFIED | RB routes not published; route count UNVERIFIED |

- **Trench & Injury Status (Oct 1 Week 4 NFL report):** OL: G Dalton Risner DNP; defense: S Jordan Battle and S Bryan Cook LP, S Kyle Dugger and DT B.J. Hill DNP. Final Sunday designations pending. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 vs Jacksonville Jaguars)

- **Primary Matchup Advantage:** Cincinnati allows −0.15 EPA/rush and stuffs 27.6% of RB runs; Jacksonville’s rushing is only +0.05 EPA/rush. Containing early-down runs can put the Jaguars behind schedule.
- **Primary Matchup Risk:** Jacksonville’s pass defense allows −0.21 EPA/pass while Burrow’s three-game offense is +0.11 EPA/pass; G Dalton Risner is DNP and the Jaguars generate 39.2% pressure.
- **Active Falsifiers:** If Jacksonville gains >0.00 EPA/designed run on at least 15 designed runs, the run-stop advantage fails.
- **Uncertainty & Gating Flags:** Three-game rates require shrinkage and opponent adjustment. UNVERIFIED: PROE, exact neutral seconds/play, individual route shares and 20+ receptions, final Sunday game status where pending, individual QB pressure split, current market/devigged price, and weather. Use league priors and wider variance for missing secondary inputs; a profile alone is not a BET/PASS verdict.
