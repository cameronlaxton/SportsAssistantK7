# Denver Broncos — Current-Season Profile (2026)
_Data: data/denver-broncos.md generated 2026-12-23T14:50:27.931159+00:00, stats window 2026 regular season Weeks 1–15, 14 games (11-3). Last-4 window: Weeks 12–15, 4 games (3-1). Last reviewed 2026-12-23._

Baseline: the October release profile `../denver-broncos.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–15, 14 games (11-3). Last-4 window: Weeks 12–15, 4 games (3-1). Offense EPA/play +0.020 (16/32), defense EPA/play allowed -0.013 (10/32); last 4: +0.010 (18/32) and -0.048 (7/32).
- Season: straight up 11-3, against the spread 9-5, over/under 8-6 (14 games). Last 4: ATS 1-3, O/U 3-1. Past cover counts describe the past; they are not probabilities.
- 11-3 with three straight wins, the last two by a combined three points. Success rate allowed is 37.6% (2/32) over the last 4.

## Offensive identity
- Passing: EPA/dropback +0.067 (18/32), last 4 +0.055 (16/32); sack rate 3.5% (2/32).
- Running: EPA/designed run -0.053 (17/32), last 4 -0.062 (21/32); success rate 42.5% (23/32); explosive play rate 7.3% (28/32).
- Style: PROE +1.2 (10/32), last 4 +2.6 (6/32); plays per game 63.4 (T-17/32). Style ranks are hypotheses: game script and quarterback changes move both.
- Average by EPA/play (+0.020 (16/32)) with B.Nix starting every game; sack rate allowed is 3.5% (2/32). J.Coleman leads the backfield (57.6% of last-4 carries) with R.Harvey at 12.1%.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.009 (9/32), last 4 +0.013 (T-11/32); sack rate 7.3% (T-6/32).
- Run defense: EPA/designed run allowed -0.050 (T-13/32), last 4 -0.120 (4/32); success rate allowed 41.1% (4/32); explosive play rate allowed 8.1% (13/32); takeaways per game 1.07 (T-19/32).
- Strong on early success and against the run (EPA/designed run allowed -0.120 (4/32) last 4), but explosives crept up to 9.4% (23/32) over the last 4 and takeaways are scarce (0.50 (T-25/32)). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 62.0%, any blitzer 35.8% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): B.Nix 537, +0.067, last 4 161.
- J.Waddle: target share 19.3% season (83 targets), 18.0% last 4; air-yard share 31.2%.
- C.Sutton: target share 14.7% season (63 targets), 10.8% last 4; air-yard share 24.6%.
- P.Bryant: target share 11.9% season (51 targets), 21.6% last 4; air-yard share 17.0%.
- R.Harvey: target share 10.7% season (46 targets), 12.9% last 4; air-yard share -3.8%.
- J.Coleman: carry share 38.1% season (128 carries), 57.6% last 4; EPA/carry +0.017.
- J.Dobbins: carry share 29.5% season (99 carries), 0.0% last 4; EPA/carry -0.131.
- A last-4 share of 0.0% means no target or carry in those games: check availability rather than reading it as a role.

## Exploitable weaknesses
- Defense Turnovers per game: 1.07 (T-19/32) season, 0.50 (T-25/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Offense Explosive play rate: 7.3% (28/32) season, 8.7% (T-14/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).

## Prop-relevant notes
- P.Bryant leads last-4 targets (21.6%) ahead of J.Waddle (18.0%); C.Sutton is down to 10.8%. Short week: Friday against Buffalo, whose run defense ranks near the bottom.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Right tackle M.McGlinchey has a high ankle sprain, usually a multi-week injury; not ruled out as of December 22. (Yahoo Sports, 2026-12-22)
- Week 15 official game statuses (final, from the NFL injury report): Jonathon Cooper (LB, ankle) out.
- Week 16 practice so far (NFL injury report, read 2026-12-23; game statuses not yet posted): no skill player listed. Other non-participants: Jonathon Cooper (LB), Alex Singleton (LB), JL Skinner (S), Eyioma Uwazurike (DE).
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-23: Caleb Lohner (TE).
- In the season table but no longer on this roster (nflverse roster file): J.Dobbins (now Jacksonville).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 16: vs. BUF, Friday 2026-12-25 16:30 ET; Empower Field at Mile High (outdoors). Schedule line: underdog by 3, total 52.5. Rest 5 days vs. 6 days. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/denver-broncos.md` (nfl_team_data.py, generated 2026-12-23T14:50:27.931159+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results.
- Yahoo Sports, NFL news live updates, 2026-12-22: https://sports.yahoo.com/nfl/live/nfl-news-injury-updates-week-16-131528276.html
- NFL official injury report, Week 15, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG15
- NFL official injury report, Week 16, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-23: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../denver-broncos.md` and its source list.
