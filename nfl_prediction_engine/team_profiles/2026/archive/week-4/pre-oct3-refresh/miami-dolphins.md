## Miami Dolphins — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:04 UTC. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 0-3). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.
- **Next Opponent:** Week 4 at Minnesota Vikings; Sun Oct 4, 2026, 4:05 p.m. ET; U.S. Bank Stadium, Minneapolis, MN. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue listing](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [RB](https://sumersports.com/players/running-back/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/); [NFL injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/mia/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked 2026-09-29 06:44:56 AM EDT (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Kansas City Chiefs 24 at Miami Dolphins 10; 0-3 after Week 3. [Week 3 result](https://nflschedules.com/weeks/2026/week-3/). Independent Week 3 game chart: -0.15 EPA/play, 29.9% success, -0.01 EPA/dropback, -0.38 EPA/designed run, 2 turnover play(s). [nflverse/nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_KC_MIA). Sharp's separately charted game box is -0.11 EPA/play and 31% success; do not average providers. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** **Confirmed.** The forecast Miami run-defense lever held Kansas City to -0.23 EPA/designed run in Week 3; Miami's cumulative rush EPA allowed is now -0.19 (5/32). [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_KC_MIA).
- **Worst Feature Hypothesis:** **Confirmed.** The predicted pass-defense risk appeared: Kansas City gained +0.49 EPA/dropback; Miami's cumulative pass EPA allowed is +0.47 (32/32). [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_KC_MIA).
- **Falsifiers Triggered:** The prior threshold required Kansas City >0 Week 3 EPA/rush on ≥15 designed rushes. The game-level designed-run proxy was -0.23, so its sign condition missed; the source does not publish the rush count in this view, and exact Sumer EPA/rush is UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Jeff Hafley / Bobby Slowik / Sean Duggan (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 173 charted plays):** 11: **60.69%** | 12: **UNVERIFIED** | 13: **UNVERIFIED**. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **74.0%** | Play action **16.8%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **34.35 s** is a different tempo measure. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definitions](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **23.5%** | Man **18.2%** | Zone **73.9%** | Four-man rush **UNVERIFIED**. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/mia/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.15 (T-25/32)** | EPA/pass **-0.14 (22/32)** | EPA/rush **-0.17 (26/32)** | Provider success **34.10% (32/32)**; Weeks 1–3. [Sumer offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Malik Willis: EPA/QB play **-0.09** (112 QB plays), completion **56.98%**, aDOT **10.08 yd**, time to throw **2.77 s**, scramble **12.04%**. Team pressure allowed **40.2%**, no-blitz pressure allowed **35.9%** (Sharp; not QB-specific). [Sumer QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.17**; De'Von Achane: 34 carries, -0.17 EPA/rush, 32.35% provider success. Rush stuff rate allowed **16.7%**, yards before contact created **1.3 yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The stronger of the two current offensive components is passing (-0.14 EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.
- **Structural Vulnerability:** The weaker component is rushing (-0.17); 40.2% pressure allowed and 16.7% rush stuff allowed provide trench context without opponent adjustment.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **+0.11 (29/32)** | EPA/pass allowed **+0.47 (32/32)** | EPA/rush allowed **-0.19 (5/32)** | Provider success allowed **49.09% (29/32)**; Weeks 1–3. [Sumer defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **28.0%** | No-blitz pressure **25.4%** | Sack conversion **0.00%** (PFR: 0 sacks / 14 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **29.8%** | Yards before contact allowed **1.0 yd/RB rush**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing has the higher EPA allowed (+0.47); this relative funnel is unadjusted for opponent strength and only three games deep.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. [Sumer WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Malik Washington | WR | 27.06% | UNVERIFIED | 1.57 | UNVERIFIED | 97 routes; 2026 cumulative |
| Darren Waller | TE | 12.04% | UNVERIFIED | 1.62 | UNVERIFIED | 69 routes; 2026 cumulative |
| Greg Dulcich | TE | 14.12% | UNVERIFIED | 1.17 | UNVERIFIED | 77 routes; 2026 cumulative |

- **Offensive Line Health (Week 4 practice report, Oct 1):** C Aaron Brewer FP; no other Miami OL practice exception listed. Full starter-by-position recheck UNVERIFIED. Practice designation is not a final Sunday game status. [NFL injuries](https://www.nfl.com/injuries/).
- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** LB Rob Beal Jr. DNP, CB Storm Duck LP; DT Zeek Biggers, CB Julius Brents, S Dante Trader Jr. and LB Joshua Uche FP. WR Caleb Douglas DNP and Chris Bell LP; RB Jaylen Wright LP. [NFL injuries](https://www.nfl.com/injuries/).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Minnesota Vikings)

- **Primary Matchup Advantage:** Miami's run defense has held opponents to -0.19 EPA/rush (5/32); Minnesota's own rushing is -0.11 EPA/rush (T-21/32). This can force a struggling Vikings attack toward dropbacks.
- **Primary Matchup Risk:** Minnesota allows -0.21 EPA/play (T-1/32), generates 43.7% pressure and allows -0.18 EPA/pass; Miami's offense is -0.15 EPA/play and allows 40.2% pressure. The Dolphins' pass defense also remains worst in the league at +0.47 allowed EPA/pass.
- **Active Falsifiers:** If Minnesota gains >0 EPA/designed run on ≥15 Week 4 designed rushes, the Miami run-defense lever fails.
- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. [Opponent vectors: Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
