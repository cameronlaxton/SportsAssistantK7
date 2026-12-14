## New York Jets — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:04 UTC. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 1-2). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.
- **Next Opponent:** Week 4 at Chicago Bears; Sun Oct 4, 2026, 1:00 p.m. ET; Soldier Field, Chicago, IL. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue listing](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [RB](https://sumersports.com/players/running-back/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/); [NFL injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/nyj/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked 2026-09-29 07:16:30 PM EDT (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** New York Jets 24 at Detroit Lions 31; 1-2 after Week 3. [Week 3 result](https://nflschedules.com/weeks/2026/week-3/). Independent Week 3 game chart: +0.10 EPA/play, 45.9% success, +0.24 EPA/dropback, -0.28 EPA/designed run, 1 turnover play(s). [nflverse/nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_NYJ_DET). Sharp's separately charted game box is +0.14 EPA/play and 52% success; do not average providers. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** **Falsified.** The proposed run-defense advantage did not shut Detroit down: the Lions gained +0.03 EPA/designed run and +0.19 EPA/play overall in Week 3. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_NYJ_DET).
- **Worst Feature Hypothesis:** **Confirmed.** New York's designed runs returned -0.28 EPA/run against Detroit, matching the projected Jets rushing vulnerability; the Jets still had +0.24 EPA/dropback, so the loss is not a blanket offensive failure. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_NYJ_DET).
- **Falsifiers Triggered:** The prior threshold was Detroit >0 Week 3 EPA/rush on ≥15 designed rushes. The nflverse designed-run sign was +0.03 (direction triggered), but the ≥15 denominator and Sumer game-only EPA/rush remain UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Aaron Glenn / Frank Reich / Brian Duker (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 196 charted plays):** 11: **59.69%** | 12: **22.45%** | 13: **9.69%**. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **46.4%** | Play action **13.8%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **33.7 s** is a different tempo measure. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definitions](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **32.7%** | Man **16.6%** | Zone **76.1%** | Four-man rush **UNVERIFIED**. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/nyj/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **+0.01 (T-11/32)** | EPA/pass **+0.21 (7/32)** | EPA/rush **-0.24 (T-28/32)** | Provider success **46.94% (9/32)**; Weeks 1–3. [Sumer offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Geno Smith: EPA/QB play **+0.11** (124 QB plays), completion **75.49%**, aDOT **7.14 yd**, time to throw **2.82 s**, scramble **6.72%**. Team pressure allowed **34.7%**, no-blitz pressure allowed **32.2%** (Sharp; not QB-specific). [Sumer QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **-0.24**; Breece Hall: 51 carries, -0.18 EPA/rush, 37.25% provider success. Rush stuff rate allowed **22.0%**, yards before contact created **1.2 yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The stronger of the two current offensive components is passing (+0.21 EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.
- **Structural Vulnerability:** The weaker component is rushing (-0.24); 34.7% pressure allowed and 22.0% rush stuff allowed provide trench context without opponent adjustment.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **-0.06 (T-13/32)** | EPA/pass allowed **-0.02 (T-16/32)** | EPA/rush allowed **-0.12 (12/32)** | Provider success allowed **47.24% (25/32)**; Weeks 1–3. [Sumer defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **31.5%** | No-blitz pressure **30.7%** | Sack conversion **32.00%** (PFR: 8 sacks / 25 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **13.3%** | Yards before contact allowed **1.4 yd/RB rush**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing has the higher EPA allowed (-0.02); this relative funnel is unadjusted for opponent strength and only three games deep.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. [Sumer WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Garrett Wilson | WR | 28.42% | UNVERIFIED | 2.27 | UNVERIFIED | 107 routes; 2026 cumulative |
| Kenyon Sadiq | TE | 14.74% | UNVERIFIED | 2.42 | UNVERIFIED | 59 routes; 2026 cumulative |
| Jeremy Ruckert | TE | 8.42% | UNVERIFIED | 1.45 | UNVERIFIED | 33 routes; 2026 cumulative |
| Isaiah Williams | WR | 9.47% | UNVERIFIED | 0.60 | UNVERIFIED | 103 routes; 2026 cumulative |

- **Offensive Line Health (Week 4 practice report, Oct 1):** G Dylan Parham DNP; full LT–RT starter availability beyond this practice entry UNVERIFIED. Practice designation is not a final Sunday game status. [NFL injuries](https://www.nfl.com/injuries/).
- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** LB Francisco Mauigoa DNP; DE Kingsley Enagbare and S Minkah Fitzpatrick LP. RB Breece Hall, WR Adonai Mitchell and TE Mason Taylor DNP; TEs Kenyon Sadiq and Jeremy Ruckert LP. [NFL injuries](https://www.nfl.com/injuries/).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Chicago Bears)

- **Primary Matchup Advantage:** New York allows -0.12 EPA/rush (12/32) against a Chicago ground game at +0.02 EPA/rush; limiting that modest Bears run vector could force Chicago to pass into the Jets' -0.02 pass EPA allowed.
- **Primary Matchup Risk:** Chicago generates 39.4% pressure against a Jets line allowing 34.7%, with G Dylan Parham DNP. The Jets' -0.24 EPA/rush (T-28/32) is a second way their drive efficiency can stall, despite Chicago allowing +0.03 rush EPA.
- **Active Falsifiers:** If Chicago gains >0.10 EPA/designed run on ≥15 designed rushes in Week 4, the Jets' run-containment lever fails.
- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. [Opponent vectors: Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
