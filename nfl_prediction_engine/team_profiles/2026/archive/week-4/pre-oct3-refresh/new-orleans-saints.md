## New Orleans Saints — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:03 UTC / 2026-10-02 10:03 Indianapolis EDT. Sample Window: **2026 Regular Season Weeks 1–3 (Record: 1–2)**.
- **Next Opponent:** Week 4 vs. Atlanta Falcons; Mon Oct 5, 2026, 8:15 p.m. ET; Caesars Superdome, New Orleans, LA. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue schedule](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/), [Week 3 box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/); [NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4); [independent Week 3 nflverse split](https://perthirtysix.com/nfl/reviews/2026_03_LV_NO). [PFR nominal alignment](https://www.pro-football-reference.com/teams/nor/2026_roster.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** SumerSports team/personnel **09-29-2026 08:25 AM EST** (provider label); SumerSports QB/TE **10-01-2026 03:47 AM EST**, WR/RB **10-01-2026 04:47 AM ET**. Sharp three-game tables and Week 3 box captured Oct 1, 2026; PerThirtySix/nflverse Week 3 split checked Oct 2, 2026; NFL practice report captured Oct 1, 2026. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** The SumerSports three-game EPA and provider success rates are cumulative; Sharp Week 3 down/distance success is a distinct single-game measure. Displayed two-decimal EPA values were Python-sorted across all 32 teams; ties share rank. Lower defensive allowed EPA is better. Sharp defensive EPA signs can differ from SumerSports, so no cross-provider EPA blend is used. PerThirtySix/nflverse Week 3 splits are a separate model; its EPA/play sometimes differs in magnitude or sign from Sharp (Saints sign conflict), so no game-level EPA blend is used. Personnel percentages use charted counts/denominators; repeated supplemental personnel fields were excluded as scraper artifacts. Route share and 20+ receiving counts are **UNVERIFIED** because a current same-window source is unavailable. Sharp's neutral pace field is play-clock usage, not situation-neutral seconds/play. Three games remain a noisy baseline; all Week 4 injury statuses are as of Oct 1, not final Sunday designations. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Lost 27–35 to Las Vegas despite +0.03 Week 3 EPA/play and 57% Sharp success on 72 plays. Four New Orleans turnovers versus zero for Las Vegas explain why the result looks worse than the down-by-down offense. [Week 3 results](https://nflschedules.com/weeks/2026/week-3/); [Sharp game box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** New Orleans rush defense (+0.07 two-game EPA/rush allowed) would improve against a Las Vegas attack at -0.29 EPA/rush. **Verdict: Confirmed.** PerThirtySix/nflverse credits Las Vegas -0.10 Week 3 EPA/designed run, supporting the Saints' run-defense lever even though Las Vegas scored 35 through other mechanisms.
- **Worst Feature Hypothesis:** The Saints' -0.06 rushing EPA would struggle against Las Vegas's -0.34 rushing EPA allowed. **Verdict: Falsified.** PerThirtySix/nflverse credits New Orleans +0.01 EPA/designed run, opposing the predicted rushing failure. Four turnovers explain more of the 27–35 loss than the run game's signed efficiency.
- **Falsifiers Triggered:** Prior threshold: Las Vegas Week 3 EPA/rush >0.00 on at least 15 designed rushes. **UNVERIFIED as a literal Sumer threshold**: the matching Sumer single-game split and required play count were not retrieved; the independent nflverse sign check below is directional, not a substitute for the original measure.
- **Independent Week 3 Split Cross-Check:** Las Vegas -0.10 EPA/designed run; New Orleans +0.01 EPA/designed run. The prior Raiders positive-run falsifier is directionally **not triggered**, subject to original provider/denominator verification. Sharp total Week 3 EPA/play for New Orleans is +0.03 while PerThirtySix reports -0.06; discrepancy **UNVERIFIED**, no blend. [PerThirtySix/nflverse game review](https://perthirtysix.com/nfl/reviews/2026_03_LV_NO).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Kellen Moore / Doug Nussmeier / Brandon Staley (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 222 charted plays):** 11: **70.27%** | 12: **16.67%** | 13: **UNVERIFIED**. Shown shares are calculated from personnel-play counts divided by the team play denominator; missing groups are not assumed zero. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **65.3%** (Sharp three-game) | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock usage proxy **29.77 s**, which is a different measure.
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **25.2%** | Man **9.9%** | Zone **80.2%** | Four-man rush **UNVERIFIED** (Sharp three-game). [PFR team page](https://www.pro-football-reference.com/teams/nor/2026_roster.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **0.00 (T-13/32)** | EPA/pass **+0.01 (T-16/32)** | EPA/rush **0.00 (T-9/32)** | Provider success **46.85% (11/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Tyler Shough: EPA/play **+0.02** (156 QB plays), completion **68.94%**, aDOT **7.78**, time to throw **2.50 s**, scramble **3.40%**; team pressure allowed **34.2%** and no-blitz pressure allowed **29.8%** (Sharp all-team dropbacks, not QB-specific). QB plays include sacks/scrambles/designed runs per SumerSports and are not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** T. Etienne: 30 carries, **-0.03 EPA/rush**, **43.33%** provider success; team rush stuff rate allowed **16.5%** (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/).
- **Structural Strength:** Sharp charts +0.03 Week 3 EPA/play and 57% down/distance success despite a four-turnover loss; PerThirtySix nflverse reports -0.06 EPA/play under a different definition, so the sign conflict is UNVERIFIED. Olave's 2.84 YPRR supports the receiving mechanism.
- **Structural Vulnerability:** The defense allows +0.10 EPA/pass and 50.00% provider success; four Week 3 giveaways and pending Monday injury reports widen variance.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed **+0.06 (26/32)** | EPA/pass allowed **+0.10 (24/32)** | EPA/rush allowed **0.00 (25/32)** | Provider success allowed **50% (30/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **31.3%** | No-blitz pressure **33.7%** | Sack conversion **25.00%** (PFR: 7 sacks / 28 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **16.3%** | Yards before contact allowed **1.8** (Sharp three-game).
- **Defensive Funnel Read:** The pass side allows more EPA (+0.10 pass vs. 0.00 rush); this is a provisional relative funnel without opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published cumulative player table):** Target share, routes run and YPRR are provider values; individual exposure windows can differ. Route share and 20+ receptions remain **UNVERIFIED**. [WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Chris Olave | WR | **29.03%** | **UNVERIFIED** | **2.84** | **UNVERIFIED** | 132 routes; lead target |
| Devaughn Vele | WR | **17.74%** | **UNVERIFIED** | **1.26** | **UNVERIFIED** | 137 routes |
| Juwan Johnson | TE | **15.32%** | **UNVERIFIED** | **1.63** | **UNVERIFIED** | 106 routes |
| Noah Fant | TE | **9.68%** | **UNVERIFIED** | **1.43** | **UNVERIFIED** | 46 routes |

- **Trench & Injury Status (Oct 1 official practice report):** The Monday Atlanta–New Orleans game shows 'No Injuries Reported' on the Oct 1 league page because its practice report is pending. Offensive line and defensive front health are **UNVERIFIED**. A prior report of LT Kelvin Banks's ankle issue requires current Week 4 status confirmation. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Atlanta Falcons)

- **Primary Matchup Advantage:** The Saints' +0.01 cumulative EPA/pass and Olave's 2.84 YPRR provide a relative passing route against Atlanta's -0.04 pass EPA allowed. It is less hostile than running into Atlanta's league-leading -0.29 rush EPA allowed; a positive matchup edge is not established.
- **Primary Matchup Risk:** Atlanta stuffs 31.3% of rushes and allows -0.29 EPA/rush, while New Orleans's pass game is only +0.01 EPA/pass against Atlanta's -0.04 pass EPA allowed. The Saints may struggle to sustain a preferred run/pass mix.
- **Active Falsifiers:** If New Orleans produces ≤0.00 Week 4 EPA/dropback on at least 20 dropbacks, the relative passing lever fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: literal Week 3 split falsifier, route share, 20+ catches, PROE, situation-neutral seconds/play, four-man rush, final Week 4 availability, opponent-adjusted efficiency, current market price and devigged comparison. Use league priors and three-game shrinkage with wider variance for pricing; do not infer an edge from record alone.
