# Minnesota Vikings — Current-Season Profile (2026)
_Data: data/minnesota-vikings.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (10-3). Last reviewed 2026-12-16._

Baseline: the October release profile `../minnesota-vikings.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 10-3; points per game 19.5 for, 15.5 against. Season EPA/play -0.054, 27/32 on offense and EPA/play allowed -0.088, 1/32 on defense; last 4: EPA/play +0.006, 19/32, EPA/play allowed +0.006, 14/32.
- 10-3 behind the season's best defense (EPA/play allowed 1/32, sack rate 1/32), though the last 4 are average (EPA/play allowed 14/32).

## Offensive identity
- Passing: EPA/dropback -0.037, 24/32 (last 4: EPA/dropback +0.001, 18/32); Sack rate allowed 7.0%, 20/32.
- Running: EPA/designed run -0.084, 23/32 (last 4: EPA/designed run -0.017, 12/32); Success rate 42.1%, 25/32; Explosive play rate 8.6%, 15/32.
- Style: Pass rate over expected (pp) +2.5, 6/32, Offensive plays per game 61.9, 25/32 (last 4: Pass rate over expected (pp) +5.4, 3/32). Style ranks are hypotheses: game script and quarterback changes move both.
- K.Cousins has taken the last 4 games' dropbacks (152, +0.008); J.Jefferson is the offense (37.4% of last-4 targets).

## Defensive identity
- Pass defense: EPA/dropback allowed -0.105, 1/32 (last 4: EPA/dropback allowed -0.017, 12/32); Sack rate (defense) 10.6%, 1/32.
- Run defense: EPA/designed run allowed -0.069, 9/32 (last 4: EPA/designed run allowed +0.018, 23/32); Success rate allowed 39.7%, 2/32; Explosive play rate allowed 8.1%, 14/32; Takeaways per game 1.62, 4/32.
- Elite season pass defense (EPA/dropback allowed 1/32) that has regressed to 12/32 over the last 4. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- K.Cousins: 186 dropbacks in 5 games, +0.029 EPA/dropback; last 4: 152 dropbacks, +0.008.
- K.Murray: 169 dropbacks in 6 games, -0.090 EPA/dropback; last 4: 0 dropbacks.
- C.Wentz: 76 dropbacks in 4 games, -0.194 EPA/dropback; last 4: 5 dropbacks, -0.234.
- J.Jefferson: target share 30.8% season (120 targets, 12 games), 37.4% last 4; air-yards share 38.3%.
- T.Hockenson: target share 17.7% season (69 targets, 12 games), 17.0% last 4; air-yards share 16.4%.
- J.Addison: target share 12.1% season (47 targets, 9 games), 6.8% last 4; air-yards share 19.4%.
- A.Jones: target share 8.7% season (34 targets, 12 games), 7.5% last 4; air-yards share 0.3%.
- A.Jones: carry share 53.9% season (164 designed runs), 39.6% last 4.
- J.Mason: carry share 35.9% season (109 designed runs), 51.0% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/play -0.054, 27/32 (last 4: EPA/play +0.006, 19/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Success rate 42.1%, 25/32 (last 4: Success rate 44.7%, 14/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/dropback -0.037, 24/32 (last 4: EPA/dropback +0.001, 18/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Offensive efficiency: EPA/play 27/32 for the season.

## Prop-relevant notes
- Jefferson's last-4 share is the highest in the league among receivers in this build; J.Mason leads the last-4 carries (51.0%).
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Yahoo Sports' Week 15 start-sit lists Cousins as the starter against Detroit.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 20:20 ET, vs DET (nflverse schedule).

## Sources
- Yahoo Sports, "Fantasy football Week 15 QB start-sit includes Cousins, Daniels, Goff, Richardson", https://sports.yahoo.com/fantasy/articles/fantasy-football-week-15-qb-154246924.html, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/minnesota-vikings.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../minnesota-vikings.md` and its source list.
