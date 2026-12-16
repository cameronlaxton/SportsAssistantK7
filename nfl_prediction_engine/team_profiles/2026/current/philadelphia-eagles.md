# Philadelphia Eagles — Current-Season Profile (2026)
_Data: data/philadelphia-eagles.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (4-9). Last reviewed 2026-12-16._

Baseline: the October release profile `../philadelphia-eagles.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 4-9; points per game 18.8 for, 26.2 against. Season EPA/play -0.079, 31/32 on offense and EPA/play allowed +0.069, 26/32 on defense; last 4: EPA/play -0.082, 27/32, EPA/play allowed +0.058, 19/32.
- 4-9; the offense is near the bottom (EPA/play 31/32, success rate 32/32, 59.8 plays a game 32/32) after J.Hurts' season ended.

## Offensive identity
- Passing: EPA/dropback -0.098, 29/32 (last 4: EPA/dropback -0.081, 28/32); Sack rate allowed 9.0%, 29/32.
- Running: EPA/designed run -0.106, 26/32 (last 4: EPA/designed run -0.090, 26/32); Success rate 37.8%, 32/32; Explosive play rate 6.0%, 31/32.
- Style: Pass rate over expected (pp) -1.7, 20/32, Offensive plays per game 59.8, 32/32 (last 4: Pass rate over expected (pp) -1.5, 17/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Milton took 112 of the last 4 games' dropbacks (-0.098); S.Barkley carries 60.0% of last-4 runs.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.117, 27/32 (last 4: EPA/dropback allowed +0.105, 20/32); Sack rate (defense) 6.2%, 18/32.
- Run defense: EPA/designed run allowed +0.003, 30/32 (last 4: EPA/designed run allowed +0.012, 22/32); Success rate allowed 44.9%, 17/32; Explosive play rate allowed 8.3%, 16/32; Takeaways per game 0.69, 32/32.
- Bottom-ten in EPA/play allowed (26/32) and last in takeaways (0.69 a game, 32/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.Hurts: 167 dropbacks in 5 games, -0.042 EPA/dropback; last 4: 0 dropbacks.
- J.Milton: 152 dropbacks in 5 games, -0.158 EPA/dropback; last 4: 112 dropbacks, -0.098.
- T.McKee: 133 dropbacks in 4 games, -0.146 EPA/dropback; last 4: 9 dropbacks, -0.071.
- D.Smith: target share 20.3% season (79 targets, 8 games), 36.2% last 4; air-yards share 30.9%.
- M.Lemon: target share 18.7% season (73 targets, 13 games), 18.1% last 4; air-yards share 15.2%.
- D.Cooper: target share 12.1% season (47 targets, 11 games), 14.3% last 4; air-yards share 18.4%.
- D.Goedert: target share 11.3% season (44 targets, 9 games), 2.9% last 4; air-yards share 8.9%.
- S.Barkley: carry share 43.2% season (114 designed runs), 60.0% last 4.
- W.Shipley: carry share 15.2% season (40 designed runs), 26.7% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Success rate 37.8%, 32/32 (last 4: Success rate 40.9%, 27/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Takeaways per game 0.69, 32/32 (last 4: Takeaways per game 1.25, T-11/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/play -0.079, 31/32 (last 4: EPA/play -0.082, 27/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Offensive success rate: 37.8% (32/32) for the season.

## Prop-relevant notes
- D.Smith dominates the last 4 (36.2% of targets); D.Goedert dropped to 2.9%. Low play volume caps everyone.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- J.Hurts is out for the season with blood clots (Yahoo Sports Week 15 injury report).
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-19 17:00 ET, vs SEA (nflverse schedule).

## Sources
- Yahoo Sports, "Fantasy Football Week 15 Injury Report", https://sports.yahoo.com/fantasy/articles/fantasy-football-week-15-injury-050931818.html, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/philadelphia-eagles.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../philadelphia-eagles.md` and its source list.
