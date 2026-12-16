# Cleveland Browns — Current-Season Profile (2026)
_Data: data/cleveland-browns.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (8-5). Last reviewed 2026-12-16._

Baseline: the October release profile `../cleveland-browns.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 8-5; points per game 19.6 for, 19.9 against. Season EPA/play -0.011, 22/32 on offense and EPA/play allowed -0.021, 9/32 on defense; last 4: EPA/play +0.059, 10/32, EPA/play allowed -0.054, 7/32.
- 8-5 and better since S.Sanders took over: last-4 EPA/play 10/32 vs 22/32 for the season.

## Offensive identity
- Passing: EPA/dropback +0.036, 17/32 (last 4: EPA/dropback +0.124, 8/32); Sack rate allowed 9.5%, 31/32.
- Running: EPA/designed run -0.115, 27/32 (last 4: EPA/designed run -0.023, 15/32); Success rate 44.0%, 17/32; Explosive play rate 7.6%, 26/32.
- Style: Pass rate over expected (pp) +1.3, 9/32, Offensive plays per game 64.7, 13/32 (last 4: Pass rate over expected (pp) +3.2, 7/32). Style ranks are hypotheses: game script and quarterback changes move both.
- Sanders is at +0.213 EPA/dropback on 58 last-4 dropbacks; the run game is poor (EPA/designed run 27/32 season) with the backfield now split three ways.

## Defensive identity
- Pass defense: EPA/dropback allowed -0.009, 10/32 (last 4: EPA/dropback allowed -0.012, 13/32); Sack rate (defense) 7.8%, 5/32.
- Run defense: EPA/designed run allowed -0.063, 10/32 (last 4: EPA/designed run allowed -0.205, 2/32); Success rate allowed 41.8%, 5/32; Explosive play rate allowed 10.0%, 30/32; Takeaways per game 1.08, T-18/32.
- A top-10 defense on success rate (41.8%, 5/32) and the run (EPA/designed run allowed 2/32 last 4), but it allows explosives (10.0%, 30/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- D.Watson: 366 dropbacks in 10 games, -0.013 EPA/dropback; last 4: 83 dropbacks, +0.045.
- S.Sanders: 97 dropbacks in 6 games, +0.128 EPA/dropback; last 4: 58 dropbacks, +0.213.
- H.Fannin: target share 20.9% season (85 targets, 13 games), 24.8% last 4; air-yards share 16.4%.
- K.Concepcion: target share 20.6% season (84 targets, 13 games), 22.5% last 4; air-yards share 24.8%.
- D.Boston: target share 16.5% season (67 targets, 12 games), 3.9% last 4; air-yards share 32.1%.
- J.Jeudy: target share 11.3% season (46 targets, 12 games), 14.0% last 4; air-yards share 19.4%.
- Q.Judkins: carry share 51.4% season (150 designed runs), 34.7% last 4.
- R.Sanders: carry share 12.7% season (37 designed runs), 28.6% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Sack rate allowed 9.5%, 31/32 (last 4: Sack rate allowed 6.5%, 15/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive play rate allowed 10.0%, 30/32 (last 4: Explosive play rate allowed 9.3%, 21/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/designed run -0.115, 27/32 (last 4: EPA/designed run -0.023, 15/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive plays allowed: 10.0% (30/32) for the season.

## Prop-relevant notes
- H.Fannin (24.8%) and K.Concepcion (22.5%) lead last-4 targets; D.Boston has fallen to 3.9%. Q.Judkins' carry share dropped to 34.7% over the last 4.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Yahoo Sports' Week 15 start-sit lists Sanders as Cleveland's starter at the Giants.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, at NYG (nflverse schedule).

## Sources
- Yahoo Sports, "Fantasy football Week 15 QB start-sit includes Cousins, Daniels, Goff, Richardson", https://sports.yahoo.com/fantasy/articles/fantasy-football-week-15-qb-154246924.html, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/cleveland-browns.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../cleveland-browns.md` and its source list.
