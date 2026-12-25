# Detroit Lions — Current-Season Profile (2026)
_Data: data/detroit-lions.md generated 2026-12-23T14:50:27.931159+00:00, stats window 2026 regular season Weeks 1–15, 14 games (11-3). Last-4 window: Weeks 12–15, 4 games (3-1). Last reviewed 2026-12-23._

Baseline: the October release profile `../detroit-lions.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–15, 14 games (11-3). Last-4 window: Weeks 12–15, 4 games (3-1). Offense EPA/play +0.122 (4/32), defense EPA/play allowed +0.050 (23/32); last 4: +0.092 (8/32) and +0.012 (14/32).
- Season: straight up 11-3, against the spread 7-6-1, over/under 9-5 (14 games). Last 4: ATS 2-2, O/U 3-1. Past cover counts describe the past; they are not probabilities.
- 11-3 and 3-1 over the last 4; fewest turnovers in the league (0.57 (1/32) a game) and an explosive rate of 10.7% (2/32).

## Offensive identity
- Passing: EPA/dropback +0.196 (3/32), last 4 +0.140 (10/32); sack rate 5.3% (T-11/32).
- Running: EPA/designed run +0.026 (5/32), last 4 +0.033 (7/32); success rate 49.7% (T-4/32); explosive play rate 10.7% (2/32).
- Style: PROE -0.2 (14/32), last 4 -0.9 (13/32); plays per game 65.2 (10/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Goff started every game. J.Gibbs has 56.6% of last-4 carries and is efficient (+0.033 (7/32) team EPA/designed run); I.Pacheco and S.Vaki shared the rest before both missed Week 15.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.086 (20/32), last 4 -0.009 (9/32); sack rate 7.9% (2/32).
- Run defense: EPA/designed run allowed -0.032 (19/32), last 4 +0.065 (T-29/32); success rate allowed 47.3% (28/32); explosive play rate allowed 7.7% (11/32); takeaways per game 1.00 (T-22/32).
- Gives up steady gains (success rate allowed 50.2% (T-29/32) last 4) and has softened against the run (+0.065 (T-29/32)), but few explosives (5.4% (2/32)). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 66.7%, any blitzer 28.2% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): J.Goff 511, +0.189, last 4 138.
- A.St. Brown: target share 29.3% season (132 targets), 28.7% last 4; air-yard share 33.8%.
- J.Williams: target share 19.1% season (86 targets), 23.8% last 4; air-yard share 34.6%.
- S.LaPorta: target share 18.4% season (83 targets), 19.7% last 4; air-yard share 16.1%.
- J.Gibbs: target share 16.0% season (72 targets), 11.5% last 4; air-yard share 0.9%.
- J.Gibbs: carry share 73.9% season (286 carries), 56.6% last 4; EPA/carry +0.084.
- S.Vaki: carry share 15.2% season (59 carries), 19.5% last 4; EPA/carry -0.065.

## Exploitable weaknesses
- Defense Success rate allowed: 47.3% (28/32) season, 50.2% (T-29/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense EPA/designed run allowed: -0.032 (19/32) season, +0.065 (T-29/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).

## Prop-relevant notes
- A.St. Brown (28.7%) and J.Williams (23.8%) lead last-4 targets, with S.LaPorta at 19.7%. Gibbs' share depends on whether Pacheco and Vaki return. Monday night game.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- A.St. Brown left Week 15 with a rib injury; coach Dan Campbell said the scan brought good news and he will play if he can. (Yahoo Sports / Rotoworld, 2026-12-22)
- S.Vaki reportedly cleared the concussion protocol on December 21; I.Pacheco (ankle) missed Week 15. (Yahoo Sports / Rotoworld, 2026-12-22)
- Week 15 official game statuses (final, from the NFL injury report): DeAndre Carter (WR, abdomen) questionable; Devin Cochran (T, knee) out; Thomas Harper (S, ankle) out; Tyler Lacy (DE, shoulder) out; Giovanni Manu (T, achilles) out; Blake Miller (T, knee) out; Isiah Pacheco (RB, ankle) out; Sione Vaki (RB, concussion) out.
- The Week 16 practice report for this team was not posted when read on 2026-12-23; Week 16 availability is UNVERIFIED.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-23: Tom Kennedy (WR), Kendrick Law (WR).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 16: vs. NYG, Monday 2026-12-28 20:15 ET; Ford Field (dome). Schedule line: favored by 5.5, total 50.5. Rest 8 days vs. 8 days. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/detroit-lions.md` (nfl_team_data.py, generated 2026-12-23T14:50:27.931159+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results.
- Yahoo Sports / Rotoworld, NFL Week 16 injury report, 2026-12-22: https://sports.yahoo.com/fantasy/articles/nfl-week-16-injury-report-222502637.html
- NFL official injury report, Week 15, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG15
- nflverse 2026 roster file, file updated 2026-12-23: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../detroit-lions.md` and its source list.
