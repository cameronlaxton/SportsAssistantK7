# Buffalo Bills — Current-Season Profile (2026)
_Data: data/buffalo-bills.md generated 2026-12-23T14:50:27.931159+00:00, stats window 2026 regular season Weeks 1–15, 14 games (12-2). Last-4 window: Weeks 12–15, 4 games (3-1). Last reviewed 2026-12-23._

Baseline: the October release profile `../buffalo-bills.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–15, 14 games (12-2). Last-4 window: Weeks 12–15, 4 games (3-1). Offense EPA/play +0.127 (3/32), defense EPA/play allowed +0.035 (19/32); last 4: +0.113 (7/32) and +0.140 (T-29/32).
- Season: straight up 12-2, against the spread 10-3-1, over/under 8-6 (14 games). Last 4: ATS 2-1-1, O/U 3-1. Past cover counts describe the past; they are not probabilities.
- 12-2 after beating Chicago 34-28. The passing game came back (EPA/dropback +0.230 (5/32) last 4) while the defense slipped badly (EPA/play allowed +0.140 (T-29/32) last 4 against +0.035 (19/32) for the season).

## Offensive identity
- Passing: EPA/dropback +0.199 (2/32), last 4 +0.230 (5/32); sack rate 5.0% (T-9/32).
- Running: EPA/designed run +0.035 (T-2/32), last 4 -0.038 (16/32); success rate 48.9% (6/32); explosive play rate 10.6% (3/32).
- Style: PROE -0.8 (15/32), last 4 -3.5 (19/32); plays per game 65.4 (9/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Allen has every dropback; J.Cook holds 75.0% of last-4 carries. Run efficiency has cooled (-0.038 (16/32) last 4 vs +0.035 (T-2/32) season).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.058 (15/32), last 4 +0.206 (26/32); sack rate 5.9% (T-17/32).
- Run defense: EPA/designed run allowed -0.010 (28/32), last 4 +0.028 (25/32); success rate allowed 46.8% (26/32); explosive play rate allowed 9.0% (21/32); takeaways per game 1.07 (T-19/32).
- Opponents are staying on schedule (success rate allowed 50.6% (31/32) last 4), hitting explosives (10.9% (30/32)) and not turning it over (0.00 (32/32) takeaways a game). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 62.8%, any blitzer 34.2% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): J.Allen 514, +0.193, last 4 142.
- K.Shakir: target share 20.4% season (81 targets), 24.3% last 4; air-yard share 12.7%.
- D.Moore: target share 18.8% season (75 targets), 24.3% last 4; air-yard share 28.0%.
- D.Kincaid: target share 14.8% season (59 targets), 16.2% last 4; air-yard share 14.8%.
- K.Coleman: target share 12.8% season (51 targets), 9.9% last 4; air-yard share 22.0%.
- J.Cook: carry share 74.4% season (290 carries), 75.0% last 4; EPA/carry +0.080.
- J.Allen: carry share 12.8% season (50 carries), 13.0% last 4; EPA/carry +0.128.

## Exploitable weaknesses
- Defense Turnovers per game: 1.07 (T-19/32) season, 0.00 (32/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense Success rate allowed: 46.8% (26/32) season, 50.6% (31/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense EPA/designed run allowed: -0.010 (28/32) season, +0.028 (25/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).

## Prop-relevant notes
- K.Shakir (24.3%) and D.Moore (24.3%) lead a two-man target tree over the last 4, with D.Kincaid at 16.2%. Cook's role is near total, with Allen also a runner (13.0% of designed carries). Short week: Friday at Denver.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Week 15 official game statuses (final, from the NFL injury report): Keleki Latu (TE, thumb) out.
- Week 16 practice so far (NFL injury report, read 2026-12-23; game statuses not yet posted): Keleki Latu (TE) did not practice. Other non-participants: Greg Gaines (DT), Landon Jackson (DE).
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-23: Josh Palmer (WR).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 16: at DEN, Friday 2026-12-25 16:30 ET; Empower Field at Mile High (outdoors). Schedule line: favored by 3, total 52.5. Rest 6 days vs. 5 days. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/buffalo-bills.md` (nfl_team_data.py, generated 2026-12-23T14:50:27.931159+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results.
- NFL official injury report, Week 15, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG15
- NFL official injury report, Week 16, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-23: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../buffalo-bills.md` and its source list.
