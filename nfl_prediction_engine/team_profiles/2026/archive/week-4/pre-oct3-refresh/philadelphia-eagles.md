## Philadelphia Eagles — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:03 UTC / 2026-10-02 10:03 Indianapolis EDT. Sample Window: **2026 Regular Season Weeks 1–3 (Record: 2–1)**.
- **Next Opponent:** Week 4 vs. Los Angeles Rams; Sun Oct 4, 2026, 1:00 p.m. ET; Lincoln Financial Field, Philadelphia, PA. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue schedule](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/), [Week 3 box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/); [NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4); [independent Week 3 nflverse split](https://perthirtysix.com/nfl/reviews/2026_03_PHI_CHI). [PFR nominal alignment](https://www.pro-football-reference.com/teams/phi/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** SumerSports team/personnel **09-29-2026 08:25 AM EST** (provider label); SumerSports QB/TE **10-01-2026 03:47 AM EST**, WR/RB **10-01-2026 04:47 AM ET**. Sharp three-game tables and Week 3 box captured Oct 1, 2026; PerThirtySix/nflverse Week 3 split checked Oct 2, 2026; NFL practice report captured Oct 1, 2026. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** The SumerSports three-game EPA and provider success rates are cumulative; Sharp Week 3 down/distance success is a distinct single-game measure. Displayed two-decimal EPA values were Python-sorted across all 32 teams; ties share rank. Lower defensive allowed EPA is better. Sharp defensive EPA signs can differ from SumerSports, so no cross-provider EPA blend is used. PerThirtySix/nflverse Week 3 splits are a separate model; its EPA/play sometimes differs in magnitude or sign from Sharp (Saints sign conflict), so no game-level EPA blend is used. Personnel percentages use charted counts/denominators; repeated supplemental personnel fields were excluded as scraper artifacts. Route share and 20+ receiving counts are **UNVERIFIED** because a current same-window source is unavailable. Sharp's neutral pace field is play-clock usage, not situation-neutral seconds/play. Three games remain a noisy baseline; all Week 4 injury statuses are as of Oct 1, not final Sunday designations. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Lost 7–27 at Chicago. The offense had -0.30 Week 3 EPA/play, 47% Sharp success on 47 plays and three turnovers; the 2–1 record masks a -0.11 three-game offensive EPA/play. [Week 3 results](https://nflschedules.com/weeks/2026/week-3/); [Sharp game box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Eagles passing (+0.07 two-game EPA/pass) would exploit Chicago's +0.07 pass EPA allowed. **Verdict: Falsified.** PerThirtySix/nflverse credits Philadelphia -0.63 Week 3 EPA/dropback, consistent with seven points, three turnovers and a drop to -0.19 Sumer cumulative EPA/pass.
- **Worst Feature Hypothesis:** Eagles rushing (-0.11 two-game EPA/rush) would struggle against Chicago's -0.08 rush EPA allowed. **Verdict: Falsified.** PerThirtySix/nflverse credits Philadelphia +0.34 EPA/designed run, directly opposing the predicted rushing weakness. The seven-point result was driven by passing/turnovers, not inefficient designed runs.
- **Falsifiers Triggered:** Prior threshold: Eagles Week 3 EPA/pass ≤0.00 on at least 20 pass plays. **UNVERIFIED as a literal Sumer threshold**: the matching Sumer single-game split and required play count were not retrieved; the independent nflverse sign check below is directional, not a substitute for the original measure.
- **Independent Week 3 Split Cross-Check:** Philadelphia -0.63 EPA/dropback but +0.34 EPA/designed run. The prior pass falsifier is directionally **triggered**; the run-risk hypothesis is falsified on process despite the loss. [PerThirtySix/nflverse game review](https://perthirtysix.com/nfl/reviews/2026_03_PHI_CHI).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Nick Sirianni / Sean Mannion / Vic Fangio (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 172 charted plays):** 11: **76.74%** | 12: **20.93%** | 13: **UNVERIFIED**. Shown shares are calculated from personnel-play counts divided by the team play denominator; missing groups are not assumed zero. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **55.8%** (Sharp three-game) | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock usage proxy **33.18 s**, which is a different measure.
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **26.8%** | Man **17.1%** | Zone **73.8%** | Four-man rush **UNVERIFIED** (Sharp three-game). [PFR team page](https://www.pro-football-reference.com/teams/phi/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.11 (T-21/32)** | EPA/pass **-0.19 (25/32)** | EPA/rush **0.00 (T-9/32)** | Provider success **39.53% (24/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Jalen Hurts: EPA/play **-0.04** (111 QB plays), completion **64.37%**, aDOT **8.44**, time to throw **3.07 s**, scramble **9.52%**; team pressure allowed **41.5%** and no-blitz pressure allowed **36.1%** (Sharp all-team dropbacks, not QB-specific). QB plays include sacks/scrambles/designed runs per SumerSports and are not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Saquon Barkley: 34 carries, **-0.04 EPA/rush**, **38.24%** provider success; team rush stuff rate allowed **18.9%** (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/).
- **Structural Strength:** Team rushing reached 0.00 EPA/rush (T-9/32) and can moderate game script if pass protection improves.
- **Structural Vulnerability:** The passing baseline is -0.19 EPA/pass; Sharp charts pressure allowed on 41.5% of dropbacks and three Week 3 giveaways.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed **+0.02 (T-22/32)** | EPA/pass allowed **+0.08 (T-21/32)** | EPA/rush allowed **-0.04 (T-19/32)** | Provider success allowed **45.45% (20/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **34.0%** | No-blitz pressure **31.1%** | Sack conversion **17.65%** (PFR: 3 sacks / 17 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **18.1%** | Yards before contact allowed **1.2** (Sharp three-game).
- **Defensive Funnel Read:** The pass side allows more EPA (+0.08 pass vs. -0.04 rush); this is a provisional relative funnel without opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published cumulative player table):** Target share, routes run and YPRR are provider values; individual exposure windows can differ. Route share and 20+ receptions remain **UNVERIFIED**. [WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| DeVonta Smith | WR | **33.33%** | **UNVERIFIED** | **2.24** | **UNVERIFIED** | 105 routes; Oct 1 DNP |
| Dontayvion Wicks | WR | **18.52%** | **UNVERIFIED** | **2.06** | **UNVERIFIED** | 87 routes |
| Dallas Goedert | TE | **12.50%** | **UNVERIFIED** | **2.19** | **UNVERIFIED** | 37 routes; missed Week 3, Oct 1 DNP |
| Johnny Mundt | TE | **4.94%** | **UNVERIFIED** | **0.33** | **UNVERIFIED** | 36 routes |

- **Trench & Injury Status (Oct 1 official practice report):** OL: OT Fred Johnson DNP. Offense: DeVonta Smith DNP, Dallas Goedert DNP, Marquise Brown DNP. Defense: Zack Baun DNP; Jihaad Campbell, Jordan Davis and Moro Ojomo LP; Jonathan Greenard FP. Final Sunday designations pending. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Los Angeles Rams)

- **Primary Matchup Advantage:** Philadelphia's 0.00 rush EPA is the cleaner offensive vector against a Rams defense allowing -0.01 EPA/rush; a run-first efficiency edge is modest and provisional.
- **Primary Matchup Risk:** The Rams allow -0.18 EPA/pass (4/32) against an Eagles pass game at -0.19; Philadelphia's 41.5% pressure allowed meets Los Angeles's 38.3% pressure generated.
- **Active Falsifiers:** If Philadelphia records ≤0.00 Week 4 EPA/rush on at least 15 designed rushes, the modest rushing lever fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: literal Week 3 split falsifier, route share, 20+ catches, PROE, situation-neutral seconds/play, four-man rush, final Week 4 availability, opponent-adjusted efficiency, current market price and devigged comparison. Use league priors and three-game shrinkage with wider variance for pricing; do not infer an edge from record alone.
