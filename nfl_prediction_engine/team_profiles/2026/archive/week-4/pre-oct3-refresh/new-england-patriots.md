## New England Patriots — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:04 UTC. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 1-2). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.
- **Next Opponent:** Week 4 at Buffalo Bills; Sun Oct 4, 2026, 1:00 p.m. ET; Highmark Stadium, Orchard Park, NY. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue listing](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [RB](https://sumersports.com/players/running-back/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/); [NFL injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/nwe/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked 2026-09-29 07:16:26 PM EDT (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** New England Patriots 6 at Jacksonville Jaguars 35; 1-2 after Week 3. [Week 3 result](https://nflschedules.com/weeks/2026/week-3/). Independent Week 3 game chart: -0.25 EPA/play, 36.7% success, -0.33 EPA/dropback, -0.13 EPA/designed run, 3 turnover play(s). [nflverse/nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_NE_JAX). Sharp's separately charted game box is -0.26 EPA/play and 40% success; do not average providers. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** **Falsified.** Jacksonville generated +0.24 EPA/designed run against the projected Patriots run-defense advantage; New England's cumulative rush EPA allowed moved to +0.01 (T-26/32). [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_NE_JAX).
- **Worst Feature Hypothesis:** **Confirmed.** The predicted passing mismatch appeared: New England posted -0.33 EPA/dropback, 36.7% success, three turnover plays and only six points. Sharp recorded 41% Week 3 pressure allowed. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_NE_JAX).
- **Falsifiers Triggered:** The prior threshold was Jacksonville >0 Week 3 EPA/rush on ≥15 designed rushes. The nflverse designed-run sign was +0.24 (direction triggered); exact rush count and Sumer game-only EPA/rush are UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Mike Vrabel / Josh McDaniels / Zak Kuhr (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 180 charted plays):** 11: **57.78%** | 12: **15.56%** | 13: **UNVERIFIED**. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **43.9%** | Play action **12.8%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **31.81 s** is a different tempo measure. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definitions](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **45.2%** | Man **28.6%** | Zone **62.9%** | Four-man rush **UNVERIFIED**. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/nwe/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.19 (28/32)** | EPA/pass **-0.31 (30/32)** | EPA/rush **-0.05 (12/32)** | Provider success **41.11% (21/32)**; Weeks 1–3. [Sumer offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Drake Maye: EPA/QB play **-0.21** (104 QB plays), completion **63.75%**, aDOT **8.82 yd**, time to throw **2.92 s**, scramble **10.10%**. Team pressure allowed **42.5%**, no-blitz pressure allowed **42.3%** (Sharp; not QB-specific). [Sumer QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.05**; Rhamondre Stevenson: 31 carries, -0.10 EPA/rush, 41.94% provider success. Rush stuff rate allowed **18.1%**, yards before contact created **0.8 yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The stronger of the two current offensive components is rushing (-0.05 EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.
- **Structural Vulnerability:** The weaker component is passing (-0.31); 42.5% pressure allowed and 18.1% rush stuff allowed provide trench context without opponent adjustment.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.10 (T-10/32)** | EPA/pass allowed **-0.18 (T-4/32)** | EPA/rush allowed **+0.01 (T-26/32)** | Provider success allowed **40.57% (7/32)**; Weeks 1–3. [Sumer defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **37.7%** | No-blitz pressure **27.1%** | Sack conversion **29.17%** (PFR: 7 sacks / 24 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **8.1%** | Yards before contact allowed **1.1 yd/RB rush**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Rushing has the higher EPA allowed (+0.01); this relative funnel is unadjusted for opponent strength and only three games deep.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. [Sumer WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [Mack Hollins](https://sumersports.com/players/fb5ef99/mack-hollins/), [Romeo Doubs](https://sumersports.com/players/0daaffa/romeo-doubs/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Mack Hollins | WR | 19.51% | UNVERIFIED | 2.17 | UNVERIFIED | 72 routes; 2026 cumulative |
| Romeo Doubs | WR | 13.41% | UNVERIFIED | 1.84 | UNVERIFIED | 79 routes; 2026 cumulative |
| Hunter Henry | TE | 12.20% | UNVERIFIED | 1.01 | UNVERIFIED | 70 routes; 2026 cumulative |
| Eli Raridon | TE | 3.85% | UNVERIFIED | 2.00 | UNVERIFIED | 16 routes; 2026 cumulative |

- **Offensive Line Health (Week 4 practice report, Oct 1):** T Morgan Moses DNP; full remaining LT–RT starter availability UNVERIFIED. Practice designation is not a final Sunday game status. [NFL injuries](https://www.nfl.com/injuries/).
- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** DT Christian Barmore and CB Christian Gonzalez DNP; LB Christian Elliss, LB Dre'Mont Jones, S Brenden Schooler and S Craig Woodson LP. QB Drake Maye FP; TE Eli Raridon LP. [NFL injuries](https://www.nfl.com/injuries/).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Buffalo Bills)

- **Primary Matchup Advantage:** New England allows -0.18 EPA/pass (T-4/32) and generates 37.7% pressure; Buffalo's pass attack is +0.23 EPA/pass but its line has allowed 40.6% pressure. The lever is disruption of Buffalo's passing efficiency, subject to Barmore/Gonzalez availability.
- **Primary Matchup Risk:** New England's offense is -0.31 EPA/pass (30/32) with 42.5% pressure allowed, facing a Buffalo defense generating 39.8% pressure; Buffalo also owns the league-leading +0.08 EPA/rush against New England's +0.01 rush EPA allowed.
- **Active Falsifiers:** If Buffalo gains >+0.20 EPA/dropback on ≥20 Week 4 dropbacks, New England's pass-disruption advantage fails.
- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. [Opponent vectors: Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
