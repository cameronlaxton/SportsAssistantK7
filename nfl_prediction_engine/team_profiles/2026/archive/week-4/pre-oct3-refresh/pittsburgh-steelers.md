## Pittsburgh Steelers — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-01 21:19 UTC / 2026-10-01 17:19 Indianapolis EDT.
- **Sample Window:** 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Week 4 at Cleveland Browns; Thu Oct 1, 2026, 8:15 p.m. ET; Huntington Bank Field, Cleveland, OH. [NFL game center](https://www.nfl.com/games/steelers-at-browns-2026-reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/); [official NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4). [PFR nominal alignment](https://www.pro-football-reference.com/teams/pit/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); Sumer QB/TE 2026-10-01 03:47 AM EST and WR/RB 04:47 AM ET; Sharp pages dated 2026-09-29 around 10:47 AM EDT; NFL practice report retrieved Oct 1, 2026. Sources are through completed Week 3. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer offense EPA is offense-signed; defensive EPA is *allowed* and lower is better. All EPA and success ranks are Python sorted from published rounded values, with shared ties; EPA/play is reconciled to total EPA / Sumer personnel-page play count. Sharp pressure/personnel/coverage use distinct denominators and are never averaged with Sumer EPA. Week 3 audit rates are nflverse-derived game EPA/dropback or designed-run values, not Sumer pass/rush EPA; exact cross-provider equality is UNVERIFIED. Provider target shares use active-game denominators. Route share and individual 20+ receptions are not published in the free tables. Any Sharp–Sumer defensive EPA sign conflict is UNVERIFIED; no blend. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator. PFR's live Cleveland/Pittsburgh defense row already includes the Oct 1 Week 4 game; Weeks 1–3 sack conversion remains UNVERIFIED.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Cincinnati Bengals 27, Pittsburgh Steelers 30. The 30–27 win came despite Cincinnati’s stronger Week 3 EPA/play (+0.28 vs +0.20), with a late Burrow strip-sack and muffed punt. Three-game Pittsburgh offense remains −0.22 EPA/play. [NFL score](https://www.nfl.com/scores/2026/week-3); [game EPA review](https://perthirtysix.com/nfl/reviews/2026_03_CIN_PIT).
- **Best Feature Hypothesis:** Steelers pass defense against Cincinnati’s weak prior passing vector: **Falsified**. Cincinnati produced +0.38 EPA/dropback on 37 Burrow attempts and 27 points. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CIN_PIT).
- **Worst Feature Hypothesis:** Steelers passing against Cincinnati pass defense: **Falsified** as an offensive constraint. Pittsburgh generated +0.24 EPA/dropback and +0.20 overall EPA/play in Week 3. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CIN_PIT).
- **Falsifiers Triggered:** The dropback proxy supports a trigger (+0.38 Cincinnati EPA/dropback; 37 Burrow pass attempts). Formal status: **Inconclusive**, because the stated Sumer pass-only EPA and pass-play count are UNVERIFIED. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_CIN_PIT).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Mike McCarthy / Brian Angelichio / Patrick Graham (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sharp sample: 183 charted plays):** 11: **69%** | 12: **23%** | 13: **3%**. Whole-percent rounded provider rows; no repeated-scrape personnel values used. [Sharp personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **47.4%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral *play clock used* **33.45 s** (distinct clock measure). [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definition](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **28.0%** | Man **7.8%** | Zone **89.8%** | Sub-package **64.0%**. Coverage percentages are charted categories, not required to sum to 100. [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/pit/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.22 (31/32)** | EPA/pass **-0.28 (29/32)** | EPA/rush **-0.13 (25/32)** | Provider success **37.37% (30/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Aaron Rodgers: EPA/QB play **-0.28** (128 QB plays), completion **58.41%**, aDOT **8.58 yd**, time to throw **2.76 s**, scramble rate **1.63%**; Mason Rudolph **−0.62** on 2 QB plays. Team pressure allowed **37.1%**; no-blitz pressure allowed **35.9%**. QB plays include designed rushes and sacks; pressure is a Sharp *team* rate, not an individual QB split. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.13**; Jaylen Warren **38 carries, -0.02 EPA/rush, 39.47% provider success** | Rush stuff rate allowed **16.1%**. [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Rushing EPA/rush (-0.13) is the stronger three-game offense component. It is still below zero, so this is only a relative strength.
- **Structural Vulnerability:** Passing EPA/pass (-0.28) is weaker; 37.1% team pressure allowed and game-script/opponent mix remain separate checks.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.07 (12/32)** | EPA/pass allowed **-0.11 (11/32)** | EPA/rush allowed **-0.03 (T-22/32)** | Provider success allowed **46.99% (23/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **36.6%** | No-blitz pressure **34.3%** | Sack conversion **UNVERIFIED**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Run Defense:** Rush stuff rate **25.3%** | Yards before contact allowed per RB rush **1.3**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Rushing is the relatively softer vector (-0.03 EPA/rush allowed); this is a three-game, unadjusted comparison, not a settled funnel.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (published season-to-date player rows; active-game exposure may differ):** Target share and YPRR come from Sumer. Route share and individual 20+ reception count remain UNVERIFIED; listed route counts preserve exposure context. [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| DK Metcalf | WR | 22.86% | UNVERIFIED | 0.78 | UNVERIFIED | 125 routes |
| Roman Wilson | WR | 17.14% | UNVERIFIED | 1.30 | UNVERIFIED | 88 routes |
| Pat Freiermuth | TE | 13.33% | UNVERIFIED | 1.27 | UNVERIFIED | 85 routes |
| Jaylen Warren | RB | 13.33% | UNVERIFIED | UNVERIFIED | UNVERIFIED | RB routes not published; route count UNVERIFIED |

- **Trench & Injury Status (Oct 1 Week 4 NFL report):** OL: no Steelers lineman listed on Thursday report, which does not prove full health; defense: CB Joey Porter Jr. OUT, CB Jalen Ramsey QUESTIONABLE, CB Brandin Echols LP, DT Yahya Black QUESTIONABLE (personal). Thursday game statuses are final per NFL report. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at Cleveland Browns)

- **Primary Matchup Advantage:** Steelers pressure generation is 36.6% against a Browns offense allowing 44.2% pressure; Cleveland C Elgton Jenkins and G Teven Jenkins are OUT, increasing interior disruption potential.
- **Primary Matchup Risk:** Pittsburgh’s −0.22 EPA/play offense faces Cleveland’s 41.5% generated pressure. The Steelers pass defense also lost CB Joey Porter Jr. for Thursday, raising the penalty for short fields.
- **Active Falsifiers:** If Pittsburgh generates <30% pressure on at least 20 Browns dropbacks, the interior-pressure lever fails.
- **Uncertainty & Gating Flags:** Three-game rates require shrinkage and opponent adjustment. UNVERIFIED: PROE, exact neutral seconds/play, individual route shares and 20+ receptions, final Sunday game status where pending, individual QB pressure split, current market/devigged price, and weather. Use league priors and wider variance for missing secondary inputs; a profile alone is not a BET/PASS verdict.
