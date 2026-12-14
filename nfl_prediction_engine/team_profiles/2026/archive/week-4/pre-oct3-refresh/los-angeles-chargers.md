## Los Angeles Chargers — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-01 21:19 UTC / 2026-10-01 17:19 Indianapolis EDT.
- **Sample Window:** 2026 Regular Season Weeks 1–3 (Record: 0–3).
- **Next Opponent:** Week 4 at Seattle Seahawks; Sun Oct 4, 2026, 4:25 p.m. ET; Lumen Field, Seattle, WA. [NFL game center](https://www.nfl.com/games/chargers-at-seahawks-2026-reg-4).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/); [official NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4). [PFR nominal alignment](https://www.pro-football-reference.com/teams/sdg/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); Sumer QB/TE 2026-10-01 03:47 AM EST and WR/RB 04:47 AM ET; Sharp pages dated 2026-09-29 around 10:47 AM EDT; NFL practice report retrieved Oct 1, 2026. Sources are through completed Week 3. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer offense EPA is offense-signed; defensive EPA is *allowed* and lower is better. All EPA and success ranks are Python sorted from published rounded values, with shared ties; EPA/play is reconciled to total EPA / Sumer personnel-page play count. Sharp pressure/personnel/coverage use distinct denominators and are never averaged with Sumer EPA. Week 3 audit rates are nflverse-derived game EPA/dropback or designed-run values, not Sumer pass/rush EPA; exact cross-provider equality is UNVERIFIED. Provider target shares use active-game denominators. Route share and individual 20+ receptions are not published in the free tables. Any Sharp–Sumer defensive EPA sign conflict is UNVERIFIED; no blend. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Los Angeles Chargers 16, Buffalo Bills 24. A 16–24 result and 0–3 record coexist with Buffalo’s five turnover plays; the Chargers still produced only −0.07 Week 3 EPA/play and 1.36 offensive points/drive. [NFL score](https://www.nfl.com/scores/2026/week-3); [game EPA review](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF).
- **Best Feature Hypothesis:** Chargers passing against Buffalo’s vulnerable pass defense: **Falsified**. Week 3 was −0.17 EPA/dropback on 34 Herbert attempts; the season pass vector remains −0.16 EPA/pass. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF).
- **Worst Feature Hypothesis:** Chargers pass defense against Buffalo’s passing: **Falsified**. Buffalo posted −0.11 EPA/dropback and five turnover plays; its 24 points did not validate the passing mismatch. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF).
- **Falsifiers Triggered:** The dropback proxy supports a trigger (−0.17 EPA/dropback; 34 Herbert pass attempts). Formal status: **Inconclusive**, because the stated Sumer pass-only EPA and pass-play count are UNVERIFIED. [Week 3 game EPA](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Jim Harbaugh / Mike McDaniel / Chris O'Leary (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sharp sample: 177 charted plays):** 11: **43%** | 12: **13%** | 13: **2%**. Whole-percent rounded provider rows; no repeated-scrape personnel values used. [Sharp personnel](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-personnel/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **68.4%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral *play clock used* **32.25 s** (distinct clock measure). [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definition](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **25.5%** | Man **11.3%** | Zone **74.9%** | Sub-package **71.0%**. Coverage percentages are charted categories, not required to sum to 100. [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/sdg/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.20 (T-29/32)** | EPA/pass **-0.16 (T-23/32)** | EPA/rush **-0.25 (T-30/32)** | Provider success **41.24% (20/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Justin Herbert: EPA/QB play **-0.18** (108 QB plays), completion **59.09%**, aDOT **9.60 yd**, time to throw **2.71 s**, scramble rate **7.69%**. Team pressure allowed **44.2%**; no-blitz pressure allowed **40.5%**. QB plays include designed rushes and sacks; pressure is a Sharp *team* rate, not an individual QB split. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.25**; Omarion Hampton **50 carries, -0.32 EPA/rush, 42% provider success** | Rush stuff rate allowed **13.6%**. [SumerSports RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** Passing EPA/pass (-0.16) is the stronger three-game offense component. It is still below zero, so this is only a relative strength.
- **Structural Vulnerability:** Rushing EPA/rush (-0.25) is weaker; 44.2% team pressure allowed and game-script/opponent mix remain separate checks.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.03 (T-16/32)** | EPA/pass allowed **+0.07 (20/32)** | EPA/rush allowed **-0.14 (10/32)** | Provider success allowed **42.56% (12/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **34.3%** | No-blitz pressure **34.6%** | Sack conversion **28.00%** (PFR: 7 sacks / 25 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **21.3%** | Yards before contact allowed per RB rush **1.0**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing is the relatively softer vector (+0.07 EPA/pass allowed); this is a three-game, unadjusted comparison, not a settled funnel.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (published season-to-date player rows; active-game exposure may differ):** Target share and YPRR come from Sumer. Route share and individual 20+ reception count remain UNVERIFIED; listed route counts preserve exposure context. [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Ladd McConkey | WR | 17.44% | UNVERIFIED | 2.54 | UNVERIFIED | 72 routes |
| Tre Harris | WR | 18.60% | UNVERIFIED | 1.96 | UNVERIFIED | 76 routes |
| Quentin Johnston | WR | 19.77% | UNVERIFIED | 0.77 | UNVERIFIED | 83 routes |
| Oronde Gadsden | TE | 8.14% | UNVERIFIED | 1.04 | UNVERIFIED | 48 routes |
| Omarion Hampton | RB | 3.49% | UNVERIFIED | UNVERIFIED | UNVERIFIED | RB routes not published; route count UNVERIFIED |

- **Trench & Injury Status (Oct 1 Week 4 NFL report):** OL: G Kayode Awosika DNP; defense: DE Justin Eboigbe DNP, CB Donte Jackson DNP, S Derwin James LP, DE Khalil Mack DNP, S Elijah Molden LP, DT Dalvin Tomlinson DNP. Final Sunday designations pending. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Upcoming Matchup Indicators & Falsifiers (Week 4 at Seattle Seahawks)

- **Primary Matchup Advantage:** Chargers run defense allows −0.14 EPA/rush versus Seattle’s −0.24 EPA/rush; early-down run stops could constrain Seattle’s pass volume.
- **Primary Matchup Risk:** Chargers pass offense is −0.16 EPA/pass with 44.2% pressure allowed, facing a Seattle defense at −0.21 EPA/play allowed and 41.7% pressure generated.
- **Active Falsifiers:** If Seattle gains >0.00 EPA/designed run on at least 15 designed runs, the proposed run-stop advantage fails.
- **Uncertainty & Gating Flags:** Three-game rates require shrinkage and opponent adjustment. UNVERIFIED: PROE, exact neutral seconds/play, individual route shares and 20+ receptions, final Sunday game status where pending, individual QB pressure split, current market/devigged price, and weather. Use league priors and wider variance for missing secondary inputs; a profile alone is not a BET/PASS verdict.
