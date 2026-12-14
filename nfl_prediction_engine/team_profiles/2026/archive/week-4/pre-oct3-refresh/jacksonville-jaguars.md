## Jacksonville Jaguars — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:04 UTC. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 2-1). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.
- **Next Opponent:** Week 4 at Cincinnati Bengals; Sun Oct 4, 2026, 1:00 p.m. ET; Paycor Stadium, Cincinnati, OH. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue listing](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [RB](https://sumersports.com/players/running-back/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/); [NFL injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/jax/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked 2026-09-29 07:16:26 PM EDT (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** New England Patriots 6 at Jacksonville Jaguars 35; 2-1 after Week 3. [Week 3 result](https://nflschedules.com/weeks/2026/week-3/). Independent Week 3 game chart: +0.23 EPA/play, 50.8% success, +0.23 EPA/dropback, +0.24 EPA/designed run, 1 turnover play(s). [nflverse/nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_NE_JAX). Sharp's separately charted game box is +0.19 EPA/play and 54% success; do not average providers. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** **Confirmed.** Jacksonville held New England to -0.33 EPA/dropback in the predicted pass-defense mismatch; the Patriots scored six with three turnovers. Jacksonville's cumulative pass EPA allowed is now -0.21 (1/32). [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_NE_JAX).
- **Worst Feature Hypothesis:** **Falsified.** Jacksonville gained +0.24 EPA/designed run against New England's projected run-defense obstacle and +0.23 EPA/play overall. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_NE_JAX).
- **Falsifiers Triggered:** The prior threshold required New England >0 Week 3 EPA/pass on ≥20 pass plays. Its nflverse dropback proxy was -0.33 (sign condition missed); exact Sumer game-only EPA/pass and pass count remain UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Liam Coen / Grant Udinski / Anthony Campanile (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 171 charted plays):** 11: **52.05%** | 12: **30.99%** | 13: **12.87%**. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **55.6%** | Play action **13.5%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **34.25 s** is a different tempo measure. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definitions](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **25.0%** | Man **20.8%** | Zone **71.4%** | Four-man rush **UNVERIFIED**. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/jax/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **+0.12 (T-5/32)** | EPA/pass **+0.20 (8/32)** | EPA/rush **+0.05 (T-3/32)** | Provider success **49.12% (5/32)**; Weeks 1–3. [Sumer offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Trevor Lawrence: EPA/QB play **+0.21** (93 QB plays), completion **66.67%**, aDOT **8.92 yd**, time to throw **2.67 s**, scramble **3.41%**. Team pressure allowed **31.0%**, no-blitz pressure allowed **24.1%** (Sharp; not QB-specific). [Sumer QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **+0.05**; Bhayshul Tuten: 43 carries, +0.04 EPA/rush, 53.49% provider success. Rush stuff rate allowed **12.0%**, yards before contact created **0.7 yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The stronger of the two current offensive components is passing (+0.20 EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.
- **Structural Vulnerability:** The weaker component is rushing (+0.05); 31.0% pressure allowed and 12.0% rush stuff allowed provide trench context without opponent adjustment.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.15 (4/32)** | EPA/pass allowed **-0.21 (1/32)** | EPA/rush allowed **-0.08 (T-15/32)** | Provider success allowed **41.07% (8/32)**; Weeks 1–3. [Sumer defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **39.2%** | No-blitz pressure **40.3%** | Sack conversion **33.33%** (PFR: 8 sacks / 24 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **17.8%** | Yards before contact allowed **1.0 yd/RB rush**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Rushing has the higher EPA allowed (-0.08); this relative funnel is unadjusted for opponent strength and only three games deep.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. [Sumer WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Parker Washington | WR | 30.26% | UNVERIFIED | 2.91 | UNVERIFIED | 76 routes; 2026 cumulative |
| Jakobi Meyers | WR | 14.47% | UNVERIFIED | 1.69 | UNVERIFIED | 78 routes; 2026 cumulative |
| Brenton Strange | TE | 13.16% | UNVERIFIED | 1.09 | UNVERIFIED | 66 routes; 2026 cumulative |

- **Offensive Line Health (Week 4 practice report, Oct 1):** T Cole Van Lanen LP; other Jacksonville LT–RT starter availability UNVERIFIED. Practice designation is not a final Sunday game status. [NFL injuries](https://www.nfl.com/injuries/).
- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** DT DaVon Hamilton, DT Albert Regis, CB Christian Braswell and CB Montaric Brown LP; CB Jarrian Jones FP. WR Jakobi Meyers LP. [NFL injuries](https://www.nfl.com/injuries/).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Cincinnati Bengals)

- **Primary Matchup Advantage:** Jacksonville allows -0.21 EPA/pass (1/32) against Cincinnati's +0.11 EPA/pass (12/32). Its 39.2% pressure generated can test whether the Bengals passing output survives a top current pass defense.
- **Primary Matchup Risk:** Cincinnati allows -0.09 EPA/pass and -0.15 EPA/rush, a tougher defense than Jacksonville faced in Week 3. Jacksonville's +0.05 rush EPA and +0.20 pass EPA are both provisional after three games; T Cole Van Lanen LP adds protection uncertainty.
- **Active Falsifiers:** If Cincinnati gains >+0.20 EPA/dropback on ≥20 Week 4 dropbacks, Jacksonville's pass-defense advantage fails.
- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. [Opponent vectors: Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
