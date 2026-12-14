## Carolina Panthers — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:03 UTC / 2026-10-02 10:03 Indianapolis EDT. Sample Window: **2026 Regular Season Weeks 1–3 (Record: 1–2)**.
- **Next Opponent:** Week 4 vs. Detroit Lions; Sun Oct 4, 2026, 8:20 p.m. ET; Bank of America Stadium, Charlotte, NC. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue schedule](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/), [Week 3 box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/); [NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4); [independent Week 3 nflverse split](https://perthirtysix.com/nfl/reviews/2026_03_CAR_CLE). [PFR nominal alignment](https://www.pro-football-reference.com/teams/car/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** SumerSports team/personnel **09-29-2026 08:25 AM EST** (provider label); SumerSports QB/TE **10-01-2026 03:47 AM EST**, WR/RB **10-01-2026 04:47 AM ET**. Sharp three-game tables and Week 3 box captured Oct 1, 2026; PerThirtySix/nflverse Week 3 split checked Oct 2, 2026; NFL practice report captured Oct 1, 2026. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** The SumerSports three-game EPA and provider success rates are cumulative; Sharp Week 3 down/distance success is a distinct single-game measure. Displayed two-decimal EPA values were Python-sorted across all 32 teams; ties share rank. Lower defensive allowed EPA is better. Sharp defensive EPA signs can differ from SumerSports, so no cross-provider EPA blend is used. PerThirtySix/nflverse Week 3 splits are a separate model; its EPA/play sometimes differs in magnitude or sign from Sharp (Saints sign conflict), so no game-level EPA blend is used. Personnel percentages use charted counts/denominators; repeated supplemental personnel fields were excluded as scraper artifacts. Route share and 20+ receiving counts are **UNVERIFIED** because a current same-window source is unavailable. Sharp's neutral pace field is play-clock usage, not situation-neutral seconds/play. Three games remain a noisy baseline; all Week 4 injury statuses are as of Oct 1, not final Sunday designations. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Lost 18–21 at Cleveland despite 360 yards. Carolina posted -0.12 Week 3 EPA/play and 36% Sharp success on 73 plays, with pressure on 52% of dropbacks; the close score hides protection strain. [Week 3 results](https://nflschedules.com/weeks/2026/week-3/); [Sharp game box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Carolina passing (+0.22 two-game EPA/pass) would exploit Cleveland's +0.07 pass EPA allowed. **Verdict: Falsified.** PerThirtySix/nflverse credits Carolina -0.12 Week 3 EPA/dropback; Sharp charts 52% pressure allowed and the three-game Sumer pass baseline fell to +0.07.
- **Worst Feature Hypothesis:** Carolina's -0.11 rushing EPA would meet Cleveland's +0.02 rush EPA allowed. **Verdict: Confirmed.** PerThirtySix/nflverse credits Carolina -0.11 EPA/designed run, supporting the predicted negative rushing direction against Cleveland.
- **Falsifiers Triggered:** Prior threshold: Carolina Week 3 EPA/pass ≤0.00 on at least 20 pass plays. **UNVERIFIED as a literal Sumer threshold**: the matching Sumer single-game split and required play count were not retrieved; the independent nflverse sign check below is directional, not a substitute for the original measure.
- **Independent Week 3 Split Cross-Check:** Carolina -0.12 EPA/dropback and -0.11 EPA/designed run. The prior Carolina nonpositive-pass falsifier is directionally **triggered**, subject to original provider/denominator verification. [PerThirtySix/nflverse game review](https://perthirtysix.com/nfl/reviews/2026_03_CAR_CLE).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Dave Canales / Brad Idzik / Ejiro Evero (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 196 charted plays):** 11: **67.35%** | 12: **26.02%** | 13: **UNVERIFIED**. Shown shares are calculated from personnel-play counts divided by the team play denominator; missing groups are not assumed zero. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **58.2%** (Sharp three-game) | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock usage proxy **31.02 s**, which is a different measure.
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **40.0%** | Man **9.5%** | Zone **85.5%** | Four-man rush **UNVERIFIED** (Sharp three-game). [PFR team page](https://www.pro-football-reference.com/teams/car/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **+0.01 (T-11/32)** | EPA/pass **+0.07 (13/32)** | EPA/rush **-0.12 (T-23/32)** | Provider success **42.86% (16/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Bryce Young: EPA/play **+0.10** (131 QB plays), completion **59.50%**, aDOT **9.64**, time to throw **2.90 s**, scramble **2.29%**; team pressure allowed **47.7%** and no-blitz pressure allowed **44.6%** (Sharp all-team dropbacks, not QB-specific). QB plays include sacks/scrambles/designed runs per SumerSports and are not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Chuba Hubbard: 41 carries, **-0.04 EPA/rush**, **46.34%** provider success; team rush stuff rate allowed **12.1%** (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/).
- **Structural Strength:** The defense allows -0.13 EPA/pass (T-9/32), while the offense remains slightly positive through the air (+0.07 EPA/pass).
- **Structural Vulnerability:** Sharp charts a league-high 47.7% cumulative pressure allowed; two listed offensive linemen and multiple pass catchers did not practice Oct 1.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed **-0.06 (T-13/32)** | EPA/pass allowed **-0.13 (T-9/32)** | EPA/rush allowed **+0.01 (T-26/32)** | Provider success allowed **41.50% (9/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **37.5%** | No-blitz pressure **31.1%** | Sack conversion **18.42%** (PFR: 7 sacks / 38 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **11.1%** | Yards before contact allowed **1.8** (Sharp three-game).
- **Defensive Funnel Read:** The run side allows more EPA (-0.13 pass vs. +0.01 rush); this is a provisional relative funnel without opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published cumulative player table):** Target share, routes run and YPRR are provider values; individual exposure windows can differ. Route share and 20+ receptions remain **UNVERIFIED**. [WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [RB](https://sumersports.com/players/running-back/). PFR-marked target shares use player targets / summed team player targets across Weeks 1–3; player-game exposure is shown in each row.

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Tetairoa McMillan | WR | **21.30%** | **UNVERIFIED** | **1.57** | **UNVERIFIED** | 123 routes |
| Jalen Coker | WR | **20.37%** | **UNVERIFIED** | **2.44** | **UNVERIFIED** | 91 routes; Oct 1 DNP |
| Tommy Tremble | TE | **10.19%** | **UNVERIFIED** | **1.30** | **UNVERIFIED** | 54 routes |
| Xavier Legette | WR | **5.56%** (PFR) | **UNVERIFIED** | **UNVERIFIED** | **UNVERIFIED** | Current Sumer public WR line unavailable; Oct 1 DNP; 6/108 team-player targets; 2 games played; [PFR team page](https://www.pro-football-reference.com/teams/car/2026.htm) |

- **Trench & Injury Status (Oct 1 official practice report):** OL: T Monroe Freeling DNP and G Damien Lewis DNP. Defense: LB Princely Umanmielen DNP, LB Devin Lloyd FP, S Nick Scott FP; CB Jaycee Horn reportedly out indefinitely with a quad injury. Offense: Jalen Coker, Chuba Hubbard, Xavier Legette and Darren Waller DNP. Final Sunday designations pending. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Detroit Lions)

- **Primary Matchup Advantage:** Carolina's +0.07 EPA/pass (13/32) faces a Detroit defense allowing +0.16 EPA/pass (27/32), a conditional opening if Young's protection and receivers improve.
- **Primary Matchup Risk:** Carolina allows pressure on 47.7% of dropbacks against Detroit's 39.5% pressure generation; Freeling, Lewis, Coker and Legette were DNP Oct 1.
- **Active Falsifiers:** If Carolina produces ≤0.00 Week 4 EPA/pass on at least 20 pass plays, the Detroit passing lever fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: literal Week 3 split falsifier, route share, 20+ catches, PROE, situation-neutral seconds/play, four-man rush, final Week 4 availability, opponent-adjusted efficiency, current market price and devigged comparison. Use league priors and three-game shrinkage with wider variance for pricing; do not infer an edge from record alone.
