## Atlanta Falcons — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:03 UTC / 2026-10-02 10:03 Indianapolis EDT. Sample Window: **2026 Regular Season Weeks 1–3 (Record: 1–2)**.
- **Next Opponent:** Week 4 at New Orleans Saints; Mon Oct 5, 2026, 8:15 p.m. ET; Caesars Superdome, New Orleans, LA. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue schedule](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/), [Week 3 box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/); [NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4); [independent Week 3 nflverse split](https://perthirtysix.com/nfl/reviews/2026_03_ATL_GB). [PFR nominal alignment](https://www.pro-football-reference.com/teams/atl/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** SumerSports team/personnel **09-29-2026 08:25 AM EST** (provider label); SumerSports QB/TE **10-01-2026 03:47 AM EST**, WR/RB **10-01-2026 04:47 AM ET**. Sharp three-game tables and Week 3 box captured Oct 1, 2026; PerThirtySix/nflverse Week 3 split checked Oct 2, 2026; NFL practice report captured Oct 1, 2026. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** The SumerSports three-game EPA and provider success rates are cumulative; Sharp Week 3 down/distance success is a distinct single-game measure. Displayed two-decimal EPA values were Python-sorted across all 32 teams; ties share rank. Lower defensive allowed EPA is better. Sharp defensive EPA signs can differ from SumerSports, so no cross-provider EPA blend is used. PerThirtySix/nflverse Week 3 splits are a separate model; its EPA/play sometimes differs in magnitude or sign from Sharp (Saints sign conflict), so no game-level EPA blend is used. Personnel percentages use charted counts/denominators; repeated supplemental personnel fields were excluded as scraper artifacts. Route share and 20+ receiving counts are **UNVERIFIED** because a current same-window source is unavailable. Sharp's neutral pace field is play-clock usage, not situation-neutral seconds/play. Three games remain a noisy baseline; all Week 4 injury statuses are as of Oct 1, not final Sunday designations. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Won 35–14 at Green Bay with 500 yards, +0.28 Week 3 EPA/play and 64% Sharp down/distance success on 64 plays. This rebound does not erase the -0.20 three-game offensive EPA/play after two poor weeks. [Week 3 results](https://nflschedules.com/weeks/2026/week-3/); [Sharp game box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Atlanta's -0.29 two-game rush EPA allowed would contain Green Bay's -0.43 rushing offense. **Verdict: Confirmed.** PerThirtySix/nflverse credits Green Bay -0.30 Week 3 EPA/designed run, directly supporting Atlanta's run-defense lever; Atlanta remains first in Sumer cumulative rush EPA allowed (-0.29).
- **Worst Feature Hypothesis:** Atlanta's -0.72 two-game EPA/pass would fail against Green Bay's +0.01 pass EPA allowed. **Verdict: Falsified.** PerThirtySix/nflverse credits Atlanta +0.34 EPA/dropback and Sharp records 35 points/+0.28 EPA/play; the predicted passing failure did not occur with Michael Penix.
- **Falsifiers Triggered:** Prior threshold: Green Bay Week 3 EPA/rush >0.00 on at least 15 designed rushes. **UNVERIFIED as a literal Sumer threshold**: the matching Sumer single-game split and required play count were not retrieved; the independent nflverse sign check below is directional, not a substitute for the original measure.
- **Independent Week 3 Split Cross-Check:** Green Bay -0.30 EPA/designed run; Atlanta +0.34 EPA/dropback. The prior Green Bay positive-run falsifier is directionally **not triggered**, subject to original provider/denominator verification. [PerThirtySix/nflverse game review](https://perthirtysix.com/nfl/reviews/2026_03_ATL_GB).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Kevin Stefanski / Tommy Rees / Jeff Ulbrich (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 190 charted plays):** 11: **54.21%** | 12: **29.47%** | 13: **13.16%**. Shown shares are calculated from personnel-play counts divided by the team play denominator; missing groups are not assumed zero. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **60.0%** (Sharp three-game) | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock usage proxy **32.51 s**, which is a different measure.
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **17.0%** | Man **16.6%** | Zone **74.3%** | Four-man rush **UNVERIFIED** (Sharp three-game). [PFR team page](https://www.pro-football-reference.com/teams/atl/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.20 (T-29/32)** | EPA/pass **-0.43 (32/32)** | EPA/rush **-0.01 (11/32)** | Provider success **45.79% (12/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Michael Penix: EPA/play **+0.23** (27 QB plays), completion **72.00%**, aDOT **7.04**, time to throw **2.15 s**, scramble **0.00%**. Prior starts: Cooper Rush **-0.75** over 46 QB plays; Jack Strand **-0.60** over 19; the pooled pass baseline crosses quarterbacks; team pressure allowed **24.4%** and no-blitz pressure allowed **24.2%** (Sharp all-team dropbacks, not QB-specific). QB plays include sacks/scrambles/designed runs per SumerSports and are not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** B. Robinson (Bijan): 66 carries, **+0.05 EPA/rush**, **51.52%** provider success (SumerSports initials require player-ID caution); team rush stuff rate allowed **14.7%** (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/).
- **Structural Strength:** Run defense allows -0.29 EPA/rush (1/32) with a 31.3% stuff rate; Week 3 offense showed a real game-level rebound with Penix.
- **Structural Vulnerability:** Pooled three-game passing is still -0.43 EPA/pass (32/32) because the quarterback sample changed; Penix has just 27 QB plays.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed **-0.11 (T-7/32)** | EPA/pass allowed **-0.04 (14/32)** | EPA/rush allowed **-0.29 (1/32)** | Provider success allowed **37.97% (6/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **44.2%** | No-blitz pressure **43.0%** | Sack conversion **14.71%** (PFR: 5 sacks / 34 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **31.3%** | Yards before contact allowed **0.9** (Sharp three-game).
- **Defensive Funnel Read:** The pass side allows more EPA (-0.04 pass vs. -0.29 rush); this is a provisional relative funnel without opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published cumulative player table):** Target share, routes run and YPRR are provider values; individual exposure windows can differ. Route share and 20+ receptions remain **UNVERIFIED**. [WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Drake London | WR | **26.03%** | **UNVERIFIED** | **3.81** | **UNVERIFIED** | 72 routes; primary downfield weapon |
| Bijan Robinson | RB | **21.92%** | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | 13 catches; routes and YPRR unpublished in RB table |
| Austin Hooper | TE | **8.22%** | **UNVERIFIED** | **1.07** | **UNVERIFIED** | 29 routes |
| Kyle Pitts | TE | **8.22%** | **UNVERIFIED** | **0.35** | **UNVERIFIED** | 57 routes |

- **Trench & Injury Status (Oct 1 official practice report):** The Monday Atlanta–New Orleans game shows 'No Injuries Reported' on the Oct 1 league page because its practice report is pending. Offensive line and key defensive game statuses are **UNVERIFIED**; do not treat the blank list as full health. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Week 4 Matchup Indicators & Falsifiers (at New Orleans Saints)

- **Primary Matchup Advantage:** Atlanta's -0.29 EPA/rush allowed (1/32) and 31.3% stuff rate confront a New Orleans rush attack at 0.00 EPA/rush; this is Atlanta's clearest defensive lever.
- **Primary Matchup Risk:** Atlanta's pooled -0.43 EPA/pass (32/32) meets a Saints pass defense allowing +0.10 (24/32). Penix's positive 27-play line is encouraging but too small to establish a new passing identity.
- **Active Falsifiers:** If New Orleans posts >0.00 Week 4 EPA/rush on at least 15 designed rushes, the Atlanta run-defense lever fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: literal Week 3 split falsifier, route share, 20+ catches, PROE, situation-neutral seconds/play, four-man rush, final Week 4 availability, opponent-adjusted efficiency, current market price and devigged comparison. Use league priors and three-game shrinkage with wider variance for pricing; do not infer an edge from record alone.
