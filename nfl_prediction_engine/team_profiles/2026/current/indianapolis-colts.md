# Indianapolis Colts — Current-Season Profile (2026)
_Data: data/indianapolis-colts.md generated 2026-12-24T18:28:28.827605+00:00, stats window 2026 regular season Weeks 1–15, 14 games (4-10). Last-4 window: Weeks 11–15, 4 games (1-3). Last reviewed 2026-12-23._

Baseline: the October release profile `../indianapolis-colts.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–15, 14 games (4-10). Last-4 window: Weeks 11–15, 4 games (1-3). Offense EPA/play -0.076 (31/32), defense EPA/play allowed +0.020 (15/32); last 4: -0.023 (24/32) and -0.029 (10/32).
- Season: straight up 4-10, against the spread 7-7, over/under 7-7 (14 games). Last 4: ATS 2-2, O/U 1-3. Past cover counts describe the past; they are not probabilities.
- 4-10 and eliminated. The passing game is last for the season (-0.136 (32/32)) and still low, though less so, over the last 4 (-0.020 (26/32)), a window that includes D.Jones' Week 11 start. A.Richardson has started since Week 12. (Playoff status: Yahoo Sports, 2026-12-22.)

## Offensive identity
- Passing: EPA/dropback -0.136 (32/32), last 4 -0.020 (26/32); sack rate 6.2% (17/32).
- Running: EPA/designed run +0.004 (8/32), last 4 -0.027 (15/32); success rate 41.2% (28/32); explosive play rate 7.8% (T-22/32).
- Style: PROE -4.7 (27/32), last 4 -9.8 (30/32); plays per game 64.4 (12/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Taylor carries 64.9% of last-4 runs and Richardson adds 22.8%. Run-leaning lately (PROE -9.8 (30/32)); success rate is only 37.5% (29/32).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.045 (14/32), last 4 -0.006 (10/32); sack rate 7.0% (10/32).
- Run defense: EPA/designed run allowed -0.014 (27/32), last 4 -0.063 (13/32); success rate allowed 43.5% (12/32); explosive play rate allowed 10.0% (T-29/32); takeaways per game 0.79 (T-29/32).
- Better over the last 4 (-0.029 (10/32), sack rate 9.4% (3/32)), though explosives remain the leak (10.0% (T-29/32) season, 10.6% (T-26/32) last 4). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 72.9%, any blitzer 21.1% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): D.Jones 407, -0.174, last 4 32; A.Richardson 111, +0.007, last 4 106.
- T.Warren: target share 20.6% season (86 targets), 27.3% last 4; air-yard share 15.1%.
- K.Allen: target share 13.9% season (58 targets), 0.0% last 4; air-yard share 14.3%.
- J.Taylor: target share 13.9% season (58 targets), 16.4% last 4; air-yard share -2.1%.
- J.Downs: target share 13.6% season (57 targets), 0.0% last 4; air-yard share 16.8%.
- J.Taylor: carry share 66.8% season (251 carries), 64.9% last 4; EPA/carry -0.057.
- S.McGowan: carry share 16.5% season (62 carries), 6.1% last 4; EPA/carry +0.121.
- A.Richardson: carry share 6.9% season (26 carries), 22.8% last 4; EPA/carry +0.081.
- A last-4 share of 0.0% means no target or carry in those games: check availability rather than reading it as a role.

## Exploitable weaknesses
- Offense EPA/dropback: -0.136 (32/32) season, -0.020 (26/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Offense EPA/play: -0.076 (31/32) season, -0.023 (24/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Offense Success rate: 41.2% (28/32) season, 37.5% (29/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).

## Prop-relevant notes
- T.Warren leads last-4 targets (27.3%); L.Treadwell and A.Gould are level at 14.5%. K.Allen and J.Downs are no longer Colts, so their season shares are history.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- A.Pierce remains on injured reserve (heel); coach Shane Steichen was non-committal on a return this season. (Yahoo Sports, 2026-12-22)
- Week 15 official game statuses (final, from the NFL injury report): Arden Key (DE, ankle) out; Will Mallory (TE, hamstring) out; Andrew Ogletree (TE, knee) out.
- Week 16 practice so far (NFL injury report, read 2026-12-23; game statuses not yet posted): Anthony Gould (WR) full; Andrew Ogletree (TE) limited. Other non-participants: Micheal Clemons (DE), Akeem Davis-Gaither (LB), Justin Walley (CB).
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-23: Mo Alie-Cox (TE), D.J. Montgomery (WR), Alec Pierce (WR), Will Mallory (TE), Carson Towt (TE).
- In the season table but no longer on this roster (nflverse roster file): D.Jones (now Atlanta), K.Allen (now San Francisco), J.Downs (now Kansas City).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 16: vs. CIN, Saturday 2026-12-26 16:30 ET; Lucas Oil Stadium (roof UNVERIFIED). Schedule line: underdog by 7, total 53.5. Rest 6 days vs. 6 days. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/indianapolis-colts.md` (nfl_team_data.py, generated 2026-12-24T18:28:28.827605+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results.
- Yahoo Sports, NFL news live updates, 2026-12-22: https://sports.yahoo.com/nfl/live/nfl-news-injury-updates-week-16-131528276.html
- NFL official injury report, Week 15, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG15
- NFL official injury report, Week 16, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-23: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../indianapolis-colts.md` and its source list.
