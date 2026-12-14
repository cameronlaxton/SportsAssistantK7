## Washington Commanders — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:03 UTC / 2026-10-02 10:03 Indianapolis EDT. Sample Window: **2026 Regular Season Weeks 1–3 (Record: 1–2)**.
- **Next Opponent:** Week 4 vs. Indianapolis Colts; Sun Oct 4, 2026, 9:30 a.m. ET; Tottenham Hotspur Stadium, London, UK. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue schedule](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/), [RB](https://sumersports.com/players/running-back/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/); [Sharp offensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/), [Week 3 box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/); [NFL Week 4 injury report](https://www.nfl.com/injuries/league/2026/reg4); [independent Week 3 nflverse split](https://perthirtysix.com/nfl/reviews/2026_03_SEA_WAS). [PFR nominal alignment](https://www.pro-football-reference.com/teams/was/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** SumerSports team/personnel **09-29-2026 08:25 AM EST** (provider label); SumerSports QB/TE **10-01-2026 03:47 AM EST**, WR/RB **10-01-2026 04:47 AM ET**. Sharp three-game tables and Week 3 box captured Oct 1, 2026; PerThirtySix/nflverse Week 3 split checked Oct 2, 2026; NFL practice report captured Oct 1, 2026. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** The SumerSports three-game EPA and provider success rates are cumulative; Sharp Week 3 down/distance success is a distinct single-game measure. Displayed two-decimal EPA values were Python-sorted across all 32 teams; ties share rank. Lower defensive allowed EPA is better. Sharp defensive EPA signs can differ from SumerSports, so no cross-provider EPA blend is used. PerThirtySix/nflverse Week 3 splits are a separate model; its EPA/play sometimes differs in magnitude or sign from Sharp (Saints sign conflict), so no game-level EPA blend is used. Personnel percentages use charted counts/denominators; repeated supplemental personnel fields were excluded as scraper artifacts. Route share and 20+ receiving counts are **UNVERIFIED** because a current same-window source is unavailable. Sharp's neutral pace field is play-clock usage, not situation-neutral seconds/play. Three games remain a noisy baseline; all Week 4 injury statuses are as of Oct 1, not final Sunday designations. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Beat Seattle 33–31, but Washington posted -0.15 Week 3 EPA/play and 35% Sharp success on 63 plays. Seattle committed three turnovers to Washington's zero; the win is materially turnover aided. [Week 3 results](https://nflschedules.com/weeks/2026/week-3/); [Sharp game box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** Washington run defense (-0.06 two-game EPA/rush allowed) would suppress Seattle's -0.16 rushing offense. **Verdict: Confirmed.** PerThirtySix/nflverse credits Seattle -0.56 Week 3 EPA/designed run, directly supporting Washington's run-defense lever; Washington's Sumer cumulative rush EPA allowed improved to -0.18.
- **Worst Feature Hypothesis:** Washington pass defense (+0.21 two-game EPA/pass allowed) would face Seattle's +0.36 passing EPA. **Verdict: Confirmed.** PerThirtySix/nflverse credits Seattle +0.14 EPA/dropback; Seattle scored 31. Washington's 3–0 turnover edge and defensive score masked the pass-defense exposure.
- **Falsifiers Triggered:** Prior threshold: Seattle Week 3 EPA/rush >0.00 on at least 15 designed rushes. **UNVERIFIED as a literal Sumer threshold**: the matching Sumer single-game split and required play count were not retrieved; the independent nflverse sign check below is directional, not a substitute for the original measure.
- **Independent Week 3 Split Cross-Check:** Seattle -0.56 EPA/designed run but +0.14 EPA/dropback. The prior Seattle positive-run falsifier is directionally **not triggered**, subject to original provider/denominator verification. [PerThirtySix/nflverse game review](https://perthirtysix.com/nfl/reviews/2026_03_SEA_WAS).

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Dan Quinn / David Blough / Daronte Jones (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 199 charted plays):** 11: **64.82%** | 12: **19.10%** | 13: **10.05%**. Shown shares are calculated from personnel-play counts divided by the team play denominator; missing groups are not assumed zero. [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **44.2%** (Sharp three-game) | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock usage proxy **32.04 s**, which is a different measure.
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **42.2%** | Man **7.6%** | Zone **81.9%** | Four-man rush **UNVERIFIED** (Sharp three-game). [PFR team page](https://www.pro-football-reference.com/teams/was/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.02 (15/32)** | EPA/pass **+0.03 (15/32)** | EPA/rush **-0.08 (T-16/32)** | Provider success **42.21% (18/32)**; Weeks 1–3. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Marcus Mariota: EPA/play **+0.03** (55 QB plays), completion **63.83%**, aDOT **9.30**, time to throw **2.75 s**, scramble **5.77%**. Jayden Daniels: **+0.08** (64 QB plays), completion **56.86%**, aDOT **9.18**, time to throw **3.07 s**, scramble **14.75%**; Week 4 status uncertain; team pressure allowed **40.9%** and no-blitz pressure allowed **39.6%** (Sharp all-team dropbacks, not QB-specific). QB plays include sacks/scrambles/designed runs per SumerSports and are not a confirmed dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** J. Croskey-Merritt: 47 carries, **-0.16 EPA/rush**, **31.91%** provider success; team rush stuff rate allowed **16.0%** (Sharp). [SumerSports RB](https://sumersports.com/players/running-back/).
- **Structural Strength:** Run defense allows -0.18 EPA/rush (T-6/32) with a 29.0% stuff rate; that is stronger than its pass defense.
- **Structural Vulnerability:** Pressure allowed is 40.9%, with three linemen limited or absent on the practice report; pass defense allows +0.15 EPA/pass.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play allowed **+0.03 (24/32)** | EPA/pass allowed **+0.15 (26/32)** | EPA/rush allowed **-0.18 (T-6/32)** | Provider success allowed **47.95% (28/32)**; Weeks 1–3. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **34.7%** | No-blitz pressure **27.9%** | Sack conversion **13.51%** (PFR: 5 sacks / 37 pressures; Weeks 1–3). [Sharp defensive line](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **29.0%** | Yards before contact allowed **0.1** (Sharp three-game).
- **Defensive Funnel Read:** The pass side allows more EPA (+0.15 pass vs. -0.18 rush); this is a provisional relative funnel without opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published cumulative player table):** Target share, routes run and YPRR are provider values; individual exposure windows can differ. Route share and 20+ receptions remain **UNVERIFIED**. [WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [RB](https://sumersports.com/players/running-back/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Terry McLaurin | WR | **23.66%** | **UNVERIFIED** | **1.41** | **UNVERIFIED** | 100 routes |
| Stefon Diggs | WR | **23.66%** | **UNVERIFIED** | **1.82** | **UNVERIFIED** | 74 routes |
| Antonio Williams | WR | **11.83%** | **UNVERIFIED** | **2.40** | **UNVERIFIED** | 43 routes |
| Chigoziem Okonkwo | TE | **10.34%** | **UNVERIFIED** | **0.76** | **UNVERIFIED** | 21 routes; share exposure may be shorter than three games |

- **Trench & Injury Status (Oct 1 official practice report):** OL: G Sam Cosmi DNP and listed Out (concussion/throat); G Nick Allegretti LP and G Lucas Patrick LP. Defense: S Nick Cross DNP and listed Out (illness); DT Javon Kinlaw, LB Frankie Luvu, DE Charles Omenihu and CB Amik Robertson LP. QB Jayden Daniels LP; availability pending. [NFL injury report](https://www.nfl.com/injuries/league/2026/reg4).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Indianapolis Colts)

- **Primary Matchup Advantage:** The Colts allow +0.10 EPA/rush (31/32) against Washington's -0.08 rushing EPA; this is Washington's clearest opponent-specific route to improve early-down efficiency.
- **Primary Matchup Risk:** Indianapolis rushes for +0.06 EPA/rush (2/32) against a strong Washington run defense (-0.18 allowed), while Washington's injury-affected line and quarterback uncertainty may suppress the offense.
- **Active Falsifiers:** If Washington posts ≤0.00 Week 4 EPA/rush on at least 15 designed rushes, the Colts run-defense lever fails.
- **Uncertainty & Gating Flags:** UNVERIFIED: literal Week 3 split falsifier, route share, 20+ catches, PROE, situation-neutral seconds/play, four-man rush, final Week 4 availability, opponent-adjusted efficiency, current market price and devigged comparison. Use league priors and three-game shrinkage with wider variance for pricing; do not infer an edge from record alone.
