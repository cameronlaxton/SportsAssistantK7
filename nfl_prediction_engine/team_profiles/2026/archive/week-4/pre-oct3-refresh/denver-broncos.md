## Denver Broncos — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-01 21:19 UTC / 2026-10-01 17:19 Indianapolis EDT.
- **Sample Window:** 2026 Regular Season Weeks 1–3 (Record: 2–1).
- **Next Opponent:** Week 4 at San Francisco 49ers; Sun Oct 4, 2026, 4:25 p.m. ET; Levi’s Stadium, Santa Clara, CA. [NFL game center](https://www.nfl.com/games/broncos-at-49ers-2026-reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/); [official NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4). [PFR nominal alignment](https://www.pro-football-reference.com/teams/den/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); Sumer QB/TE 2026-10-01 03:47 AM EST and WR/RB 04:47 AM ET; Sharp pages dated 2026-09-29 around 10:47 AM EDT; NFL practice report retrieved Oct 1, 2026. Sources are through completed Week 3. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer offense EPA is offense-signed; defensive EPA is *allowed* and lower is better. All EPA and success ranks are Python sorted from published rounded values, with shared ties; EPA/play is reconciled to total EPA / Sumer personnel-page play count. Sharp pressure/personnel/coverage use distinct denominators and are never averaged with Sumer EPA. Week 3 audit rates are nflverse-derived game EPA/dropback or designed-run values, not Sumer pass/rush EPA; exact cross-provider equality is UNVERIFIED. Provider target shares use active-game denominators. Route share and individual 20+ receptions are not published in the free tables. Any Sharp–Sumer defensive EPA sign conflict is UNVERIFIED; no blend. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Los Angeles Rams 26, Denver Broncos 30. Denver scored six defensive points and benefited from two Rams turnover plays; the Broncos offense produced only 18 TD/FG points plus conversions and negative EPA/play. [NFL score](https://www.nfl.com/scores/2026/week-3); [game EPA review](https://perthirtysix.com/nfl/reviews/2026_03_LA_DEN).
- **Best Feature Hypothesis:** Denver pass defense against the Rams: **Falsified on efficiency**, despite two interceptions. The Rams recorded +0.02 EPA/dropback on 55 Stafford attempts and 390 passing yards; one pick became a 66-yard defensive touchdown. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_LA_DEN).
- **Worst Feature Hypothesis:** Denver passing into the Rams pass defense: **Confirmed**. Denver posted −0.09 EPA/dropback, −0.04 offense EPA/play and only 36.7% offensive success while winning 30–26. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_LA_DEN).
- **Falsifiers Triggered:** The dropback proxy supports a trigger (+0.02 EPA/dropback; 55 Stafford pass attempts). Formal status: **Inconclusive**, because the stated Sumer pass-only EPA and pass-play count are UNVERIFIED. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_LA_DEN).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Sean Payton / Davis Webb / Vance Joseph (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sharp sample: 162 charted plays):** 11: **59%** | 12: **23%** | 13: **6%**. Whole-percent rounded provider rows; no repeated-scrape personnel values used. [Sharp personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **50.0%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral *play clock used* **33.24 s** (distinct clock measure). [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definition](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **40.7%** | Man **28.4%** | Zone **65.2%** | Sub-package **65.0%**. Coverage percentages are charted categories, not required to sum to 100. [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/den/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.14 (24/32)** | EPA/pass **-0.16 (T-23/32)** | EPA/rush **-0.11 (T-21/32)** | Provider success **39.16% (26/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Bo Nix: EPA/QB play **-0.15** (110 QB plays), completion **60.22%**, aDOT **6.48 yd**, time to throw **2.80 s**, scramble rate **1.01%**. Team pressure allowed **43.0%**; no-blitz pressure allowed **40.3%**. QB plays include designed rushes and sacks; pressure is a Sharp *team* rate, not an individual QB split. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.11**; J.K. Dobbins **35 carries, -0.17 EPA/rush, 34.29% provider success** | Rush stuff rate allowed **14.1%**. [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Rushing EPA/rush (-0.11) is the stronger three-game offense component. It is still below zero, so this is only a relative strength.
- **Structural Vulnerability:** Passing EPA/pass (-0.16) is weaker; 43.0% team pressure allowed and game-script/opponent mix remain separate checks.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.02 (T-19/32)** | EPA/pass allowed **-0.13 (T-9/32)** | EPA/rush allowed **+0.13 (32/32)** | Provider success allowed **43.63% (16/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **40.0%** | No-blitz pressure **39.2%** | Sack conversion **28.57%** (PFR: 8 sacks / 28 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **15.9%** | Yards before contact allowed per RB rush **0.6**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Rushing is the relatively softer vector (+0.13 EPA/rush allowed); this is a three-game, unadjusted comparison, not a settled funnel.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (published season-to-date player rows; active-game exposure may differ):** Target share and YPRR come from Sumer. Route share and individual 20+ reception count remain UNVERIFIED; listed route counts preserve exposure context. [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Jaylen Waddle | WR | 22.99% | UNVERIFIED | 1.90 | UNVERIFIED | individual player page; 79 routes |
| Evan Engram | TE | 9.20% | UNVERIFIED | 0.98 | UNVERIFIED | 61 routes |
| Nate Adkins | TE | 5.75% | UNVERIFIED | 2 | UNVERIFIED | 20 routes |
| J.K. Dobbins | RB | 2.30% | UNVERIFIED | UNVERIFIED | UNVERIFIED | RB routes not published; route count UNVERIFIED |

- **Trench & Injury Status (Oct 1 Week 4 NFL report):** OL: no Broncos lineman listed on the current practice report, which does not prove full health; defense: DE Zach Allen LP, LB Dondrea Tillman DNP. Final Sunday designations pending. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at San Francisco 49ers)

- **Primary Matchup Advantage:** No positive signed EPA matchup is verified. Denver’s 40.0% pressure generation is its strongest testable resistance lever against San Francisco’s +0.60 EPA/pass, but the 49ers have allowed only 25.8% pressure and Zach Allen is LP.
- **Primary Matchup Risk:** San Francisco leads the three-game offensive table at +0.32 EPA/play and +0.60 EPA/pass versus Denver’s −0.13 pass EPA allowed. Denver’s +0.13 rush EPA allowed also offers little relief.
- **Active Falsifiers:** If Denver generates <30% pressure on at least 20 49ers dropbacks, its disruption lever fails.
- **Uncertainty & Gating Flags:** Three-game rates require shrinkage and opponent adjustment. UNVERIFIED: PROE, exact neutral seconds/play, individual route shares and 20+ receptions, final Sunday game status where pending, individual QB pressure split, current market/devigged price, and weather. Use league priors and wider variance for missing secondary inputs; a profile alone is not a BET/PASS verdict.
