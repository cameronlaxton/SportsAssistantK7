## Tennessee Titans — Tactical & Metric Profile

- **Snapshot:** Compiled 2026-10-02 14:04 UTC. Sample Window: 2026 Regular Season Weeks 1–3 (Record: 0-3). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.
- **Next Opponent:** Week 4 at Baltimore Ravens; Sun Oct 4, 2026, 1:00 p.m. ET; M&T Bank Stadium, Baltimore, MD. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-4); [venue listing](https://nflschedules.com/weeks/2026/week-4/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), [QB](https://sumersports.com/players/quarterback/), [RB](https://sumersports.com/players/running-back/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/), [DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/), [tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/), [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/), [pace](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/); [NFL injury report](https://www.nfl.com/injuries/). [PFR nominal alignment](https://www.pro-football-reference.com/teams/oti/2026.htm); [PFR team advanced defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked 2026-10-01 03:16:53 PM EDT (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending. PFR nominal alignment checked Oct 2, 2026; team defensive table captured 2026-10-03T01:04:26+00:00 (rows gated by game count).
- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded. PFR's 3-4/4-3 label is a nominal season classification, not front usage. PFR sack conversion is calculated only from PFR sacks and PFR pressures; Sharp pressure percentages retain a separate charting denominator.

### 0. Weekly Matchup & Falsifier Audit (Week 3)

- **Previous Matchup Result:** Tennessee Titans 7 at New York Giants 12; 0-3 after Week 3. [Week 3 result](https://nflschedules.com/weeks/2026/week-3/). Independent Week 3 game chart: -0.15 EPA/play, 40.4% success, -0.18 EPA/dropback, -0.09 EPA/designed run, 1 turnover play(s). [nflverse/nflfastR game review](https://perthirtysix.com/nfl/reviews/2026_03_TEN_NYG). Sharp's separately charted game box is -0.18 EPA/play and 37% success; do not average providers. [Sharp advanced box](https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/).
- **Best Feature Hypothesis:** **Confirmed.** The forecast Titans run-defense lever held New York to -0.06 EPA/designed run; Tennessee's cumulative rush EPA allowed is -0.10 (T-13/32). The 7-12 loss reflects Tennessee's own inefficient offense, not a successful Giants attack. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_TEN_NYG).
- **Worst Feature Hypothesis:** **Falsified.** New York managed -0.18 EPA/dropback against the projected Tennessee pass-defense risk, even though the Giants won. [Week 3 split evidence](https://perthirtysix.com/nfl/reviews/2026_03_TEN_NYG).
- **Falsifiers Triggered:** The prior threshold was New York >0 Week 3 EPA/rush on ≥15 designed rushes. Its nflverse designed-run proxy was -0.06 (sign condition missed); exact Sumer game-only EPA/rush and count remain UNVERIFIED.

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: Robert Saleh / Brian Daboll / Gus Bradley (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: 157 charted plays):** 11: **71.97%** | 12: **19.11%** | 13: **UNVERIFIED**. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **45.2%** | Play action **15.9%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **UNVERIFIED** is a different tempo measure. [Sharp offensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/); [pace definitions](https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/).
- **Defensive Base & Tendencies:** Nominal front **4-3** (PFR season classification) | Blitz **19.1%** | Man **13.5%** | Zone **80.8%** | Four-man rush **UNVERIFIED**. [Sharp defensive tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/). [PFR team page](https://www.pro-football-reference.com/teams/oti/2026.htm).

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **-0.11 (T-21/32)** | EPA/pass **-0.21 (27/32)** | EPA/rush **+0.05 (T-3/32)** | Provider success **42.68% (17/32)**; Weeks 1–3. [Sumer offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** Cameron Ward: EPA/QB play **-0.13** (102 QB plays), completion **62.50%**, aDOT **6.30 yd**, time to throw **2.74 s**, scramble **6.06%**. Team pressure allowed **29.3%**, no-blitz pressure allowed **28.4%** (Sharp; not QB-specific). [Sumer QB](https://sumersports.com/players/quarterback/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Rushing Vector:** Team EPA/rush **+0.05**; Tony Pollard: 38 carries, -0.05 EPA/rush, 42.11% provider success. Rush stuff rate allowed **12.5%**, yards before contact created **1.5 yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/); [Sharp OL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).
- **Structural Strength:** The stronger of the two current offensive components is rushing (+0.05 EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.
- **Structural Vulnerability:** The weaker component is passing (-0.21); 29.3% pressure allowed and 12.5% rush stuff allowed provide trench context without opponent adjustment.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **+0.00 (21/32)** | EPA/pass allowed **+0.11 (25/32)** | EPA/rush allowed **-0.10 (T-13/32)** | Provider success allowed **43.52% (14/32)**; Weeks 1–3. [Sumer defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **31.6%** | No-blitz pressure **32.5%** | Sack conversion **28.57%** (PFR: 6 sacks / 21 pressures; Weeks 1–3). [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/). [PFR Team Advanced Defense](https://www.pro-football-reference.com/years/2026/opp.htm#advanced_defense).
- **Run Defense:** Rush stuff rate **20.0%** | Yards before contact allowed **1.2 yd/RB rush**. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).
- **Defensive Funnel Read:** Passing has the higher EPA allowed (+0.11); this relative funnel is unadjusted for opponent strength and only three games deep.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. [Sumer WR](https://sumersports.com/players/wide-receiver/); [TE](https://sumersports.com/players/tight-end/).

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
| Wan'Dale Robinson | WR | 22.50% | UNVERIFIED | 1.28 | UNVERIFIED | 81 routes; 2026 cumulative |
| Elic Ayomanor | WR | 11.25% | UNVERIFIED | 1.47 | UNVERIFIED | 62 routes; 2026 cumulative |
| Gunnar Helm | TE | 13.75% | UNVERIFIED | 0.81 | UNVERIFIED | 68 routes; 2026 cumulative |

- **Offensive Line Health (Week 4 practice report, Oct 1):** No Tennessee OL practice exception listed; full LT–RT starter availability UNVERIFIED. Practice designation is not a final Sunday game status. [NFL injuries](https://www.nfl.com/injuries/).
- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** DE John Franklin-Myers DNP. RB Tony Pollard and RB Tyjae Spears DNP; both statuses materially affect the proposed rushing lever. [NFL injuries](https://www.nfl.com/injuries/).

### 5. Week 4 Matchup Indicators & Falsifiers (vs. Baltimore Ravens)

- **Primary Matchup Advantage:** Tennessee has +0.05 EPA/rush (T-3/32) against Baltimore's -0.04 rush EPA allowed (T-19/32), a modest signed rushing opportunity if Pollard or Spears can play. The Titans' defense also allows -0.10 EPA/rush against a +0.05 Ravens rushing attack.
- **Primary Matchup Risk:** Baltimore produces +0.25 EPA/pass (T-2/32) against Tennessee's +0.11 pass EPA allowed (25/32); Tennessee's own -0.21 EPA/pass gives little margin if this becomes a pass-heavy chase script.
- **Active Falsifiers:** If Tennessee's Week 4 designed runs average ≤0 EPA/play on ≥15 designed rushes, the proposed rushing advantage fails.
- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. [Opponent vectors: Sumer offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/).
