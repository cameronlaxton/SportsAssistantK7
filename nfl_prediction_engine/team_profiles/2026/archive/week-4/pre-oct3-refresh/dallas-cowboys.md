## Dallas Cowboys — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:03 UTC / 2026-10-02 10:03 Indianapolis EDT. Sample Window: **2026 Regular Season Weeks 1–3 (Record: 1–2)**.
- **Next Opponent:** Week 4 at Houston Texans; Sun Oct 4, 2026, 1:00 p.m. ET; Reliant Stadium, Houston, TX. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue schedule](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/), [Week 3 box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/); [NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4); [independent Week 3 nflverse split](https://perthirtysix.com/nfl/reviews/2026_03_BAL_DAL). [PFR nominal alignment](https://www.pro-football-reference.com/teams/dal/2026_splits.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** SumerSports team/personnel **09-29-2026 08:25 AM EST** (provider label); SumerSports QB/TE **10-01-2026 03:47 AM EST**, WR/RB **10-01-2026 04:47 AM ET**. Sharp three-game tables and Week 3 box captured Oct 1, 2026; PerThirtySix/nflverse Week 3 split checked Oct 2, 2026; NFL practice report captured Oct 1, 2026. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** The SumerSports three-game EPA and provider success rates are cumulative; Sharp Week 3 down/distance success is a distinct single-game measure. Displayed two-decimal EPA values were Python-sorted across all 32 teams; ties share rank. Lower defensive allowed EPA is better. Sharp defensive EPA signs can differ from SumerSports, so no cross-provider EPA blend is used. PerThirtySix/nflverse Week 3 splits are a separate model; its EPA/play sometimes differs in magnitude or sign from Sharp (Saints sign conflict), so no game-level EPA blend is used. Personnel percentages use charted counts/denominators; repeated supplemental personnel fields were excluded as scraper artifacts. Route share and 20+ receiving counts are **UNVERIFIED** because a current same-window source is unavailable. Sharp's neutral pace field is play-clock usage, not situation-neutral seconds/play. Three games remain a noisy baseline; all Week 4 injury statuses are as of Oct 1, not final Sunday designations. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Lost 31–34 to Baltimore in Rio. Dallas produced +0.09 Week 3 EPA/play and 45% Sharp down/distance success on 71 plays, with one turnover; the defeat does not erase its positive three-game offensive vector. [Week 3 results](https://nflschedules.com/weeks/2026/week-3/); [Sharp game box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Dallas passing (+0.34 two-game EPA/pass) would exploit Baltimore's pass defense. **Verdict: Confirmed.** PerThirtySix/nflverse credits Dallas +0.15 Week 3 EPA/dropback; Dallas scored 31 and retained +0.25 cumulative Sumer EPA/pass. This supports the lever without equating the two EPA definitions.
- **Worst Feature Hypothesis:** Dallas pass defense (+0.32 two-game allowed EPA/pass) would expose it to Baltimore's passing. **Verdict: Confirmed.** PerThirtySix/nflverse credits Baltimore +0.57 EPA/dropback; Baltimore scored 34 and Dallas's Sumer cumulative pass EPA allowed worsened to +0.37.
- **Falsifiers Triggered:** Prior threshold: Dallas Week 3 EPA/pass ≤0.00 on at least 20 pass plays. **UNVERIFIED as a literal Sumer threshold**: the matching Sumer single-game split and required play count were not retrieved; the independent nflverse sign check below is directional, not a substitute for the original measure.
- **Independent Week 3 Split Cross-Check:** Dallas +0.15 EPA/dropback and -0.01 EPA/designed run; Baltimore +0.57 EPA/dropback. The Dallas pass threshold is directionally **not triggered**, subject to original provider/denominator verification. [PerThirtySix/nflverse game review](https://perthirtysix.com/nfl/reviews/2026_03_BAL_DAL).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Brian Schottenheimer / Klayton Adams / Christian Parker (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 177 charted plays):** 11: **67.23%** | 12: **16.95%** | 13: **UNVERIFIED**. Shown shares are calculated from personnel-play counts divided by the team play denominator; missing groups are not assumed zero. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **54.2%** (Sharp three-game) | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock usage proxy **30.82 s**, which is a different measure.
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **24.5%** | Man **20.2%** | Zone **72.0%** | Four-man rush **UNVERIFIED** (Sharp three-game). [PFR team page](https://www.pro-football-reference.com/teams/dal/2026_splits.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **+0.13 (4/32)** | EPA/pass **+0.25 (T-2/32)** | EPA/rush **-0.06 (T-13/32)** | Provider success **48.02% (7/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Dak Prescott: EPA/play **+0.24** (118 QB plays), completion **69.52%**, aDOT **7.50**, time to throw **2.58 s**, scramble **7.69%**; team pressure allowed **32.5%** and no-blitz pressure allowed **30.4%** (Sharp all-team dropbacks, not QB-specific). QB plays include sacks/scrambles/designed runs per SumerSports and are not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** J. Williams: 43 carries, **-0.08 EPA/rush**, **44.19%** provider success; team rush stuff rate allowed **18.8%** (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/).
- **Structural Strength:** Three-game passing is +0.25 EPA/pass (T-2/32), backed by Lamb's 3.19 YPRR on 97 routes. Treat the rank as provisional after three games.
- **Structural Vulnerability:** The pass defense allows +0.37 EPA/pass and 54.40% provider success overall; Dallas has also allowed pressure on 32.5% of dropbacks.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed **+0.14 (T-31/32)** | EPA/pass allowed **+0.37 (T-30/32)** | EPA/rush allowed **-0.04 (T-19/32)** | Provider success allowed **54.40% (32/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **33.7%** | No-blitz pressure **31.6%** | Sack conversion **10.00%** (PFR: 2 sacks / 20 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **16.3%** | Yards before contact allowed **1.2** (Sharp three-game).
- **Defensive Funnel Read:** The pass side allows more EPA (+0.37 pass vs. -0.04 rush); this is a provisional relative funnel without opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published cumulative player table):** Target share, routes run and YPRR are provider values; individual exposure windows can differ. Route share and 20+ receptions remain **UNVERIFIED**. [WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [RB](https://sumersports.com/players/running-back/). PFR-marked target shares use player targets / summed team player targets across Weeks 1–3; player-game exposure is shown in each row.

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| CeeDee Lamb | WR | **24.75%** | **UNVERIFIED** | **3.19** | **UNVERIFIED** | 97 routes; lead receiver |
| George Pickens | WR | **24.75%** | **UNVERIFIED** | **1.46** | **UNVERIFIED** | 103 routes; co-lead target share |
| Ryan Flournoy | WR | **17.82%** (PFR) | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | Current Sumer public WR line unavailable; 18/101 team-player targets; 3 games played; [PFR team page](https://www.pro-football-reference.com/teams/dal/2026_advanced.htm) |

- **Trench & Injury Status (Oct 1 official practice report):** OL: no Cowboys offensive lineman on the Oct 1 report. Defense: CB Cobie Durant DNP, S Malik Hooker LP, LB DeMarvion Overshown DNP, CB Shavon Revel Jr. DNP. Final Sunday designations pending. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Week 4 Matchup Indicators & Falsifiers (at Houston Texans)

- **Primary Matchup Advantage:** Dallas +0.25 EPA/pass against Houston +0.05 EPA/pass allowed (19/32); passing remains the more credible Dallas attack vector.
- **Primary Matchup Risk:** Dallas allows +0.37 EPA/pass (T-30/32), leaving a rebound path for Houston despite its -0.10 passing EPA baseline. Houston's pressure generation is 39.4% against Dallas's 32.5% pressure allowed.
- **Active Falsifiers:** If Dallas records ≤0.00 Week 4 EPA/pass on at least 20 pass plays, the passing advantage fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: literal Week 3 split falsifier, route share, 20+ catches, PROE, situation-neutral seconds/play, four-man rush, final Week 4 availability, opponent-adjusted efficiency, current market price and devigged comparison. Use league priors and three-game shrinkage with wider variance for pricing; do not infer an edge from record alone.
