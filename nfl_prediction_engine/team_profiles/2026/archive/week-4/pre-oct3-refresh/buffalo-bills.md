## Buffalo Bills — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:04 UTC. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 3-0). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.
- **Next Opponent:** Week 4 vs. New England Patriots; Sun Oct 4, 2026, 1:00 p.m. ET; Highmark Stadium, Orchard Park, NY. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue listing](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [RB](https://sumersports.com/players/running-back/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/); [NFL injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/buf/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked 2026-09-29 07:16:33 PM EDT (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Los Angeles Chargers 16 at Buffalo Bills 24; 3-0 after Week 3. [Week 3 result](https://nflschedules.com/weeks/2026/week-3/). Independent Week 3 game chart: -0.02 EPA/play, 50.0% success, -0.11 EPA/dropback, +0.07 EPA/designed run, 5 turnover play(s). [nflverse/nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF). Sharp's separately charted game box is -0.03 EPA/play and 47% success; do not average providers. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** **Falsified.** The proposed +0.45 Bills passing vs. +0.20 Chargers pass-defense lever produced -0.11 EPA/dropback in the independent Week 3 game report; the Bills won despite negative offensive EPA/play (-0.02). [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF).
- **Worst Feature Hypothesis:** **Falsified.** The Chargers had -0.17 EPA/dropback against the Bills, so the predicted pass-defense exposure did not materialize in game-level efficiency. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF).
- **Falsifiers Triggered:** The prior threshold was Bills Week 3 EPA/pass ≤0.00 on ≥20 pass plays. The nflverse dropback proxy was -0.11 (direction triggered); exact Sumer EPA/pass and its pass-play count for this one game are UNVERIFIED, so the literal threshold is not certified.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Joe Brady / Pete Carmichael / Jim Leonhard (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 184 charted plays):** 11: **41.85%** | 12: **20.11%** | 13: **32.07%**. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **57.6%** | Play action **22.8%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **32.75 s** is a different tempo measure. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definitions](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **3-4** (PFR season classification) | Blitz **23.4%** | Man **11.1%** | Zone **79.9%** | Four-man rush **UNVERIFIED**. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/buf/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **+0.16 (2/32)** | EPA/pass **+0.23 (5/32)** | EPA/rush **+0.08 (1/32)** | Provider success **48.37% (6/32)**; Weeks 1–3. [Sumer offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Josh Allen: EPA/QB play **+0.23** (122 QB plays), completion **65.12%**, aDOT **10.65 yd**, time to throw **2.90 s**, scramble **6.93%**. Team pressure allowed **40.6%**, no-blitz pressure allowed **38.6%** (Sharp; not QB-specific). [Sumer QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **+0.08**; James Cook: 58 carries, +0.06 EPA/rush, 50.00% provider success. Rush stuff rate allowed **7.1%**, yards before contact created **3.2 yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The stronger of the two current offensive components is passing (+0.23 EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.
- **Structural Vulnerability:** The weaker component is rushing (+0.08); 40.6% pressure allowed and 7.1% rush stuff allowed provide trench context without opponent adjustment.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **+0.05 (25/32)** | EPA/pass allowed **+0.08 (T-21/32)** | EPA/rush allowed **+0.01 (T-26/32)** | Provider success allowed **47.74% (27/32)**; Weeks 1–3. [Sumer defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **39.8%** | No-blitz pressure **40.8%** | Sack conversion **25.00%** (PFR: 9 sacks / 36 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **22.5%** | Yards before contact allowed **1.1 yd/RB rush**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing has the higher EPA allowed (+0.08); this relative funnel is unadjusted for opponent strength and only three games deep.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. [Sumer WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/); [Khalil Shakir](https://sumersports.com/players/d0ebe78/khalil-shakir/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Dalton Kincaid | TE | 20.73% | UNVERIFIED | 3.76 | UNVERIFIED | 70 routes; 2026 cumulative |
| DJ Moore | WR | 21.95% | UNVERIFIED | 2.83 | UNVERIFIED | 59 routes; 2026 cumulative |
| Khalil Shakir | WR | 18.29% | UNVERIFIED | 1.49 | UNVERIFIED | 63 routes; 2026 cumulative |
| Keon Coleman | WR | 10.98% | UNVERIFIED | 1.60 | UNVERIFIED | 63 routes; 2026 cumulative |

- **Offensive Line Health (Week 4 practice report, Oct 1):** G Ar'maj Reed-Adams FP; no other Buffalo OL practice exception listed. Full starter-by-position recheck UNVERIFIED. Practice designation is not a final Sunday game status. [NFL injuries](https://www.nfl.com/injuries/).
- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** CB Christian Benford DNP, LB Joe Andreessen DNP, DE T.J. Sanders DNP; S Damar Hamlin LP, DT Deone Walker LP; LB Terrel Bernard and LB Bradley Chubb FP. WR Keon Coleman DNP and DJ Moore LP affect the passing lever. [NFL injuries](https://www.nfl.com/injuries/).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. New England Patriots)

- **Primary Matchup Advantage:** Buffalo's +0.08 EPA/rush (1/32) meets New England's +0.01 rush EPA allowed (T-26/32); the run game is the cleaner vector against a Patriots pass defense allowing -0.18 EPA/pass.
- **Primary Matchup Risk:** Buffalo's 40.6% pressure allowed meets New England's 37.7% pressure generated, while the Patriots allow -0.18 EPA/pass (T-4/32). Benford's DNP also matters to Buffalo's +0.08 pass EPA allowed.
- **Active Falsifiers:** If Buffalo's Week 4 designed-run EPA/play is ≤0 on ≥15 designed rushes, the proposed rushing advantage fails.
- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. [Opponent vectors: Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
