# Cincinnati Bengals — Current-Season Profile (2026)
_Data: data/cincinnati-bengals.md generated 2026-12-29T14:37:08.953672+00:00, stats window 2026 regular season Weeks 1–16, 15 games (10-5). Last-4 window: Weeks 13–16, 4 games (2-2). Last reviewed 2026-12-29._

Baseline: the October release profile `../cincinnati-bengals.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–16, 15 games (10-5). Last-4 window: Weeks 13–16, 4 games (2-2). Offense EPA/play +0.113 (4/32), defense EPA/play allowed +0.030 (T-17/32); last 4: +0.024 (16/32) and +0.085 (27/32).
- Season: straight up 10-5, against the spread 8-6-1, over/under 9-6 (15 games). Last 4: ATS 2-2, O/U 3-1. Past cover counts describe the past; they are not probabilities.
- 10-5 after winning 41-23 at Indianapolis with five takeaways. A win over Baltimore on Thursday clinches the AFC North. (Playoff scenarios: Sports Illustrated, 2026-12-29.)

## Offensive identity
- Passing: EPA/dropback +0.193 (3/32), last 4 +0.038 (15/32); sack rate 4.8% (8/32).
- Running: EPA/designed run -0.045 (14/32), last 4 -0.001 (11/32); success rate, all plays 50.0% (T-3/32); explosive play rate, all plays 9.1% (8/32).
- Style: PROE +9.0 (1/32), last 4 +5.4 (3/32); plays per game 63.1 (T-19/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Burrow started every game; J.Chase has 38.5% of last-4 targets. S.Perine ran 20 times for 137 yards in Week 16 with C.Brown out. Most pass-heavy team for the season (PROE +9.0 (1/32)).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.062 (19/32), last 4 +0.145 (24/32); sack rate 6.0% (16/32).
- Run defense: EPA/designed run allowed -0.025 (25/32), last 4 +0.001 (24/32). All plays: success rate allowed 46.3% (24/32); explosive play rate allowed 10.0% (31/32); takeaways per game 1.47 (T-6/32).
- Takeaways hide the problem: 2.25 (T-1/32) a game over the last 4, but +0.145 (24/32) against the pass and last in explosives allowed (11.8% (32/32)). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 75.6%, any blitzer 20.6% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): J.Burrow 623, +0.196, last 4 168.
- J.Chase: target share 29.2% season (153 targets), 38.5% last 4; air-yard share 39.9%.
- T.Higgins: target share 17.6% season (92 targets), 11.9% last 4; air-yard share 29.7%.
- C.Brown: target share 14.7% season (77 targets), 9.6% last 4; air-yard share -0.6%.
- C.Brown: carry share 52.4% season (165 carries), 36.2% last 4; EPA/carry -0.062.
- S.Perine: carry share 34.3% season (108 carries), 38.3% last 4; EPA/carry -0.015.

## Exploitable weaknesses
- Defense Explosive play rate allowed: 10.0% (31/32) season, 11.8% (32/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense Success rate allowed: 46.3% (24/32) season, 48.6% (T-27/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense EPA/play allowed: +0.030 (T-17/32) season, +0.085 (27/32) last 4. Falsifier: 16/32 or better over Weeks 16–17 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Falsifier not met over Weeks 15–16: Defense explosive play rate allowed 12.4% (31/32).

## Prop-relevant notes
- Chase dominates targets while T.Higgins is at 11.9% over the last 4 against 17.6% for the season. If Brown plays, expect a split with Perine rather than his season share (52.4%). Thursday game.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- C.Brown (ankle) was estimated as a full participant on Monday's report after missing Week 16; coach Zac Taylor called him day-by-day. (Bengals injury report, Monday 2026-12-28; Forbes via Yahoo Sports, 2026-12-28)
- J.Burrow (ribs) was estimated as a full participant and S.Perine (knee) as limited; Monday was a walkthrough, so the report is an estimate. (Bengals injury report, Monday 2026-12-28)
- Week 16 official game statuses (final, from the NFL injury report): Jonathan Allen (DT, not injury related - resting player) questionable; Swayze Bozeman (LB, neck) out; Chase Brown (RB, ankle) questionable; Oren Burks (LB, groin) questionable; Kyle Dugger (S, ankle) out; Cedric Johnson (DE, shoulder) out; Colbie Young (WR, ribs) questionable.
- Only Monday's estimated participation was posted for Week 17; game statuses are UNVERIFIED.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-29: Tanner Hudson (TE), Erick All (TE).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 17: vs. BAL, Thursday 2026-12-31 20:15 ET; Paycor Stadium (outdoors). Schedule line: favored by 8.5, total 51.5. Rest 5 days vs. 4 days; division game. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/cincinnati-bengals.md` (nfl_team_data.py, generated 2026-12-29T14:37:08.953672+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results. Single-game Week 16 figures and the Weeks 15–16 falsifier ranks were computed from the same captures with nfl_team_data.py's play filter.
- Forbes via Yahoo Sports, Fantasy Football Week 17 Injury Report, 2026-12-28: https://sports.yahoo.com/fantasy/articles/fantasy-football-week-17-injury-034850726.html
- Sports Illustrated, NFL Week 17 clinching scenarios, 2026-12-29: https://www.si.com/nfl/nfl-week-17-playoff-clinching-scenarios-2026
- Cincinnati Bengals official injury report, Week 17, 2026-12-28, read 2026-12-29: https://www.bengals.com/team/injury-report/week/REG-17
- Bengals.com, Week 17 injury report (walkthrough note), 2026-12-28: https://www.bengals.com/news/week-17-2026-injury-report-ravens-bengals
- NFL official injury report, Week 16, read 2026-12-29: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-29: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../cincinnati-bengals.md` and its source list.
