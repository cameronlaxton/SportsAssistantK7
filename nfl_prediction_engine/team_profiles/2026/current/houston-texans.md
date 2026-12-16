# Houston Texans — Current-Season Profile (2026)
_Data: data/houston-texans.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (5-8). Last reviewed 2026-12-16._

Baseline: the October release profile `../houston-texans.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 5-8; points per game 24.2 for, 21.5 against. Season EPA/play +0.054, 10/32 on offense and EPA/play allowed +0.014, 14/32 on defense; last 4: EPA/play +0.038, 13/32, EPA/play allowed -0.013, 12/32.
- 5-8 with a good passing offense and a poor run game; 71.8 plays a game over the last 4 (1/32).

## Offensive identity
- Passing: EPA/dropback +0.127, 8/32 (last 4: EPA/dropback +0.114, 10/32); Sack rate allowed 5.3%, 8/32.
- Running: EPA/designed run -0.123, 28/32 (last 4: EPA/designed run -0.157, 30/32); Success rate 43.2%, 20/32; Explosive play rate 8.1%, 16/32.
- Style: Pass rate over expected (pp) +3.0, 5/32, Offensive plays per game 67.3, 6/32 (last 4: Pass rate over expected (pp) +4.0, 5/32). Style ranks are hypotheses: game script and quarterback changes move both.
- C.Stroud at +0.108 EPA/dropback; the run game is 28/32 (season) and 30/32 (last 4) in EPA/designed run, with D.Montgomery now leading carries (46.5% last 4).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.019, 14/32 (last 4: EPA/dropback allowed -0.020, 11/32); Sack rate (defense) 8.0%, 3/32.
- Run defense: EPA/designed run allowed -0.019, 24/32 (last 4: EPA/designed run allowed +0.011, 21/32); Success rate allowed 41.9%, 6/32; Explosive play rate allowed 9.1%, 22/32; Takeaways per game 0.85, T-26/32.
- Stingy on success rate (41.9%, 6/32) but the pass rush faded (4.4% sack rate, 27/32 last 4). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- C.Stroud: 502 dropbacks in 13 games, +0.108 EPA/dropback; last 4: 168 dropbacks, +0.074.
- N.Collins: target share 18.4% season (84 targets, 11 games), 19.2% last 4; air-yards share 25.8%.
- X.Hutchinson: target share 16.9% season (77 targets, 13 games), 15.2% last 4; air-yards share 20.9%.
- D.Schultz: target share 14.0% season (64 targets, 13 games), 9.9% last 4; air-yards share 10.8%.
- W.Marks: target share 8.1% season (37 targets, 12 games), 9.9% last 4; air-yards share 0.7%.
- W.Marks: carry share 45.7% season (137 designed runs), 30.3% last 4.
- D.Montgomery: carry share 32.7% season (98 designed runs), 46.5% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/designed run -0.123, 28/32 (last 4: EPA/designed run -0.157, 30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive play rate 8.1%, 16/32 (last 4: Explosive play rate 7.0%, 27/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Sack rate (defense) 8.0%, 3/32 (last 4: Sack rate (defense) 4.4%, 27/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run offense: EPA/designed run -0.157 (30/32) over the last 4.

## Prop-relevant notes
- N.Collins (19.2%) and X.Hutchinson (15.2%) lead last-4 targets; T.Dell rose to 11.9%. Backfield moved from W.Marks to Montgomery.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Opponent note: Jacksonville's T.Lawrence is in concussion protocol for this game (SI, Dec 2026).
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, vs JAX (nflverse schedule).

## Sources
- Sports Illustrated, "Texans Could Face Jaguars Without Trevor Lawrence in Week 15", https://www.si.com/nfl/texans/onsi/texans-could-face-jaguars-without-trevor-lawrence-in-week-15, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/houston-texans.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../houston-texans.md` and its source list.
