# Kansas City Chiefs — Current-Season Profile (2026)
_Data: data/kansas-city-chiefs.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (9-4). Last reviewed 2026-12-16._

Baseline: the October release profile `../kansas-city-chiefs.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 9-4; points per game 24.5 for, 16.6 against. Season EPA/play +0.102, 6/32 on offense and EPA/play allowed -0.067, 4/32 on defense; last 4: EPA/play +0.074, 8/32, EPA/play allowed -0.068, 5/32.
- 9-4 with a top-5 pass defense (EPA/dropback allowed 1/32 last 4) and the league's lowest sack rate allowed (3.3%, 1/32).

## Offensive identity
- Passing: EPA/dropback +0.164, 6/32 (last 4: EPA/dropback +0.175, 6/32); Sack rate allowed 3.3%, 1/32.
- Running: EPA/designed run +0.021, 6/32 (last 4: EPA/designed run -0.074, 25/32); Success rate 48.5%, 7/32; Explosive play rate 9.6%, 4/32.
- Style: Pass rate over expected (pp) +5.0, 2/32, Offensive plays per game 63.4, 18/32 (last 4: Pass rate over expected (pp) +2.3, 9/32). Style ranks are hypotheses: game script and quarterback changes move both.
- P.Mahomes at +0.168 EPA/dropback over the last 4; the run game has faded (EPA/designed run 25/32 last 4) and explosives dropped to 6.6% (30/32 last 4).

## Defensive identity
- Pass defense: EPA/dropback allowed -0.090, 2/32 (last 4: EPA/dropback allowed -0.165, 1/32); Sack rate (defense) 5.6%, 23/32.
- Run defense: EPA/designed run allowed -0.083, 7/32 (last 4: EPA/designed run allowed -0.024, 17/32); Success rate allowed 42.1%, 8/32; Explosive play rate allowed 6.5%, 3/32; Takeaways per game 1.15, 17/32.
- Allows the fewest explosives over the last 4 (4.8%, 1/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- P.Mahomes: 459 dropbacks in 13 games, +0.156 EPA/dropback; last 4: 148 dropbacks, +0.168.
- T.Kelce: target share 19.6% season (82 targets, 13 games), 23.2% last 4; air-yards share 21.2%.
- X.Worthy: target share 15.1% season (63 targets, 13 games), 9.4% last 4; air-yards share 23.4%.
- R.Rice: target share 14.4% season (60 targets, 10 games), 15.9% last 4; air-yards share 12.4%.
- K.Walker: target share 10.5% season (44 targets, 10 games), 5.1% last 4; air-yards share -1.1%.
- K.Walker: carry share 63.5% season (198 designed runs), 42.4% last 4.
- E.Johnson: carry share 28.8% season (90 designed runs), 45.7% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Explosive play rate 9.6%, 4/32 (last 4: Explosive play rate 6.6%, 30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/designed run +0.021, 6/32 (last 4: EPA/designed run -0.074, 25/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run offense over the last 4: EPA/designed run -0.074 (25/32).

## Prop-relevant notes
- T.Kelce leads last-4 targets (23.2%); E.Johnson now out-carries K.Walker over the last 4 (45.7% vs 42.4%). Mahomes' hamstring is the key input.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- P.Mahomes has a left hamstring injury from the Cincinnati game and expects to play (Forbes, Dec 15).
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-21 20:15 ET, vs NE (nflverse schedule).

## Sources
- Forbes, "Fantasy Football Week 15 Injury Report: Patrick Mahomes, Tucker Kraft And More", 2026-12-15, https://www.forbes.com/sites/bryantoporek/2026/12/15/fantasy-football-week-15-injury-report-patrick-mahomes-tucker-kraft-and-more/.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/kansas-city-chiefs.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../kansas-city-chiefs.md` and its source list.
