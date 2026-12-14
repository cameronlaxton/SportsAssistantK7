## Houston Texans — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:04 UTC. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 0-3). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.
- **Next Opponent:** Week 4 vs. Dallas Cowboys; Sun Oct 4, 2026, 1:00 p.m. ET; Reliant Stadium, Houston, TX (venue label as listed by the schedule source). [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue listing](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [RB](https://sumersports.com/players/running-back/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/); [NFL injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/htx/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked 2026-09-29 09:42:25 AM EDT (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Houston Texans 17 at Indianapolis Colts 19; 0-3 after Week 3. [Week 3 result](https://nflschedules.com/weeks/2026/week-3/). Independent Week 3 game chart: -0.09 EPA/play, 41.2% success, -0.04 EPA/dropback, -0.17 EPA/designed run, 0 turnover play(s). [nflverse/nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_HOU_IND). Sharp's separately charted game box is -0.09 EPA/play and 39% success; do not average providers. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** **Falsified.** Houston's proposed passing leverage versus Indianapolis' +0.28 prior pass EPA allowed produced -0.04 EPA/dropback and -0.09 EPA/play in Week 3, despite zero turnover plays. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_HOU_IND).
- **Worst Feature Hypothesis:** **Falsified.** Indianapolis generated -0.13 EPA/dropback against the projected Houston pass-defense risk. The Colts won 19-17, but their passing efficiency did not validate the prior risk lever. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_HOU_IND).
- **Falsifiers Triggered:** The prior threshold was Houston ≤0.00 Week 3 EPA/pass on ≥20 pass plays. The nflverse dropback proxy was -0.04 (direction triggered); literal Sumer game-only EPA/pass and pass-play count remain UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: DeMeco Ryans / Nick Caley / Matt Burke (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 202 charted plays):** 11: **66.83%** | 12: **14.36%** | 13: **UNVERIFIED**. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **55.9%** | Play action **13.9%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **32.78 s** is a different tempo measure. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definitions](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **21.1%** | Man **11.5%** | Zone **85.7%** | Four-man rush **UNVERIFIED**. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/htx/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.09 (20/32)** | EPA/pass **-0.10 (21/32)** | EPA/rush **-0.08 (T-16/32)** | Provider success **41.09% (22/32)**; Weeks 1–3. [Sumer offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** C.J. Stroud: EPA/QB play **-0.02** (137 QB plays), completion **60.00%**, aDOT **9.21 yd**, time to throw **2.85 s**, scramble **3.70%**. Team pressure allowed **39.1%**, no-blitz pressure allowed **38.9%** (Sharp; not QB-specific). [Sumer QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.08**; David Montgomery: 37 carries, -0.34 EPA/rush, 29.73% provider success. Rush stuff rate allowed **25.4%**, yards before contact created **0.6 yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The stronger of the two current offensive components is rushing (-0.08 EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.
- **Structural Vulnerability:** The weaker component is passing (-0.10); 39.1% pressure allowed and 25.4% rush stuff allowed provide trench context without opponent adjustment.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.02 (T-19/32)** | EPA/pass allowed **+0.05 (19/32)** | EPA/rush allowed **-0.13 (11/32)** | Provider success allowed **36.26% (4/32)**; Weeks 1–3. [Sumer defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **39.4%** | No-blitz pressure **34.9%** | Sack conversion **47.83%** (PFR: 11 sacks / 23 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **16.4%** | Yards before contact allowed **0.6 yd/RB rush**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing has the higher EPA allowed (+0.05); this relative funnel is unadjusted for opponent strength and only three games deep.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. [Sumer WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [Nico Collins](https://sumersports.com/players/cfbab9d/nico-collins/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Dalton Schultz | TE | 22.32% | UNVERIFIED | 1.99 | UNVERIFIED | 103 routes; 2026 cumulative |
| Xavier Hutchinson | WR | 18.75% | UNVERIFIED | 1.17 | UNVERIFIED | 103 routes; 2026 cumulative |
| Nico Collins | WR | 27.03% | UNVERIFIED | 2.03 | UNVERIFIED | 37 routes; 2026 cumulative |

- **Offensive Line Health (Week 4 practice report, Oct 1):** T Trent Brown DNP and G Ed Ingram LP; full LT–RT starter recheck beyond listed exceptions UNVERIFIED. Practice designation is not a final Sunday game status. [NFL injuries](https://www.nfl.com/injuries/).
- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** LB Azeez Al-Shaair DNP; DE Will Anderson Jr., DE Jadeveon Clowney, DE Logan Hall and S Calen Bullock LP. WR Nico Collins and TE Dalton Schultz LP. [NFL injuries](https://www.nfl.com/injuries/).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Dallas Cowboys)

- **Primary Matchup Advantage:** Dallas allows +0.37 EPA/pass (T-30/32) and +0.14 EPA/play (T-31/32). This is a concrete rebound opportunity for Houston's -0.10 EPA/pass attack if Trent Brown and Ed Ingram can protect Stroud.
- **Primary Matchup Risk:** Dallas gains +0.25 EPA/pass (T-2/32) against Houston's +0.05 pass EPA allowed, while Texans T Trent Brown DNP and G Ed Ingram LP threaten Houston's own passing opportunity.
- **Active Falsifiers:** If Houston posts ≤0 EPA/dropback on ≥20 Week 4 dropbacks, the passing-rebound advantage against Dallas fails.
- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. [Opponent vectors: Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
