## Indianapolis Colts — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:04 UTC. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 1-2). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.
- **Next Opponent:** Week 4 vs. Washington Commanders in London; Sun Oct 4, 2026, 9:30 a.m. ET; Tottenham Hotspur Stadium, London, UK (schedule lists Colts as away). [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue listing](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [RB](https://sumersports.com/players/running-back/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/); [NFL injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/clt/2026_roster.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked 2026-09-29 09:42:25 AM EDT (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Houston Texans 17 at Indianapolis Colts 19; 1-2 after Week 3. [Week 3 result](https://nflschedules.com/weeks/2026/week-3/). Independent Week 3 game chart: -0.11 EPA/play, 40.8% success, -0.13 EPA/dropback, -0.09 EPA/designed run, 3 turnover play(s). [nflverse/nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_HOU_IND). Sharp's separately charted game box is -0.10 EPA/play and 45% success; do not average providers. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** **Falsified.** The proposed Colts passing benefit against Houston's weak cumulative pass defense did not surface: Indianapolis produced -0.13 EPA/dropback and -0.11 EPA/play in Week 3. The 19-17 win came despite three turnover plays; on other plays the nflverse report shows +0.10 EPA/play, so the negative overall rate is partly turnover driven. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_HOU_IND).
- **Worst Feature Hypothesis:** **Falsified.** Houston generated -0.04 EPA/dropback against the predicted Colts pass-defense exposure and scored 17; the Colts' cumulative pass EPA allowed improved from +0.28 to +0.17. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_HOU_IND).
- **Falsifiers Triggered:** The prior threshold was Colts ≤0.00 Week 3 EPA/pass on ≥20 pass plays. The nflverse dropback proxy was -0.13 (direction triggered); literal Sumer game-only EPA/pass and count remain UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Shane Steichen / Jim Bob Cooter / Lou Anarumo (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 187 charted plays):** 11: **58.82%** | 12: **28.88%** | 13: **9.63%**. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **63.6%** | Play action **20.3%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **33.67 s** is a different tempo measure. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definitions](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **25.2%** | Man **30.1%** | Zone **61.1%** | Four-man rush **UNVERIFIED**. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/clt/2026_roster.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.08 (T-18/32)** | EPA/pass **-0.20 (26/32)** | EPA/rush **+0.06 (2/32)** | Provider success **40.64% (23/32)**; Weeks 1–3. [Sumer offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Daniel Jones: EPA/QB play **-0.16** (111 QB plays), completion **66.33%**, aDOT **6.63 yd**, time to throw **2.68 s**, scramble **3.70%**. Team pressure allowed **37.0%**, no-blitz pressure allowed **29.6%** (Sharp; not QB-specific). [Sumer QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **+0.06**; Jonathan Taylor: 66 carries, +0.02 EPA/rush, 37.88% provider success. Rush stuff rate allowed **20.5%**, yards before contact created **1.0 yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The stronger of the two current offensive components is rushing (+0.06 EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.
- **Structural Vulnerability:** The weaker component is passing (-0.20); 37.0% pressure allowed and 20.5% rush stuff allowed provide trench context without opponent adjustment.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **+0.14 (T-31/32)** | EPA/pass allowed **+0.17 (28/32)** | EPA/rush allowed **+0.10 (31/32)** | Provider success allowed **50.26% (31/32)**; Weeks 1–3. [Sumer defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **32.1%** | No-blitz pressure **31.0%** | Sack conversion **38.89%** (PFR: 7 sacks / 18 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **14.3%** | Yards before contact allowed **1.6 yd/RB rush**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing has the higher EPA allowed (+0.17); this relative funnel is unadjusted for opponent strength and only three games deep.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. [Sumer WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [Alec Pierce](https://sumersports.com/players/0f4afe5/alec-pierce/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Josh Downs | WR | 25.53% | UNVERIFIED | 1.96 | UNVERIFIED | 95 routes; 2026 cumulative |
| Tyler Warren | TE | 23.40% | UNVERIFIED | 0.93 | UNVERIFIED | 96 routes; 2026 cumulative |
| Alec Pierce | WR | 11.86% | UNVERIFIED | 2.48 | UNVERIFIED | 29 routes; 2026 cumulative |

- **Offensive Line Health (Week 4 practice report, Oct 1):** No Colts OL practice exception listed; full LT–RT starter/availability recheck UNVERIFIED. Practice designation is not a final Sunday game status. [NFL injuries](https://www.nfl.com/injuries/).
- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** DT Grover Stewart DNP; LB Akeem Davis-Gaither and CB Charvarius Ward FP. TE Mo Alie-Cox DNP and WR Keenan Allen LP. Washington G Sam Cosmi OUT and G Nick Allegretti/ G Lucas Patrick LP on the same report. [NFL injuries](https://www.nfl.com/injuries/).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Washington Commanders)

- **Primary Matchup Advantage:** Washington allows +0.15 EPA/pass (26/32) and blitzes 42.2%; the Colts' 2.68-second Daniel Jones release offers a path for the -0.20 Colts passing vector to rebound if the ball comes out before pressure. This is an opportunity, not an established offensive strength.
- **Primary Matchup Risk:** Indianapolis allows +0.17 EPA/pass (28/32) and +0.10 EPA/rush (31/32); Washington's offense is +0.03 EPA/pass, and the Colts' Grover Stewart DNP may weaken an already poor run front.
- **Active Falsifiers:** If Indianapolis stays ≤0 EPA/dropback on ≥20 Week 4 dropbacks, the proposed passing rebound against Washington's pass defense fails.
- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. [Opponent vectors: Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
