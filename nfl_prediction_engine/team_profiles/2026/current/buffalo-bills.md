# Buffalo Bills — Current-Season Profile (2026)
_Data: data/buffalo-bills.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (11-2). Last reviewed 2026-12-16._

Baseline: the October release profile `../buffalo-bills.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 11-2; points per game 30.0 for, 21.6 against. Season EPA/play +0.116, 4/32 on offense and EPA/play allowed +0.021, 17/32 on defense; last 4: EPA/play +0.052, 11/32, EPA/play allowed +0.036, 16/32.
- 11-2, but the last 4 games are quieter: EPA/play fell from 4/32 to 11/32 and explosive rate from 3/32 to 28/32.

## Offensive identity
- Passing: EPA/dropback +0.175, 4/32 (last 4: EPA/dropback +0.120, 9/32); Sack rate allowed 5.1%, 7/32.
- Running: EPA/designed run +0.037, 2/32 (last 4: EPA/designed run -0.033, 18/32); Success rate 49.0%, 6/32; Explosive play rate 10.2%, 3/32.
- Style: Pass rate over expected (pp) -0.9, 18/32, Offensive plays per game 66.2, 8/32 (last 4: Pass rate over expected (pp) -0.6, 14/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Allen is efficient (+0.116 EPA/dropback season) and J.Cook carries 76.1% of last-4 designed runs; the run game's efficiency has dipped (EPA/designed run 2/32 season, 18/32 last 4).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.017, 13/32 (last 4: EPA/dropback allowed +0.025, 15/32); Sack rate (defense) 5.8%, 20/32.
- Run defense: EPA/designed run allowed -0.013, 27/32 (last 4: EPA/designed run allowed +0.024, 24/32); Success rate allowed 46.9%, 27/32; Explosive play rate allowed 8.5%, T-19/32; Takeaways per game 1.23, T-14/32.
- A bend-don't-break profile: EPA/dropback allowed 13/32 but success rate allowed 27/32 and EPA/designed run allowed 27/32. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.Allen: 415 dropbacks in 13 games, +0.116 EPA/dropback; last 4: 136 dropbacks, +0.045.
- K.Shakir: target share 20.3% season (76 targets, 13 games), 24.2% last 4; air-yards share 12.8%.
- D.Moore: target share 17.9% season (67 targets, 10 games), 22.7% last 4; air-yards share 26.5%.
- D.Kincaid: target share 14.9% season (56 targets, 12 games), 10.9% last 4; air-yards share 15.1%.
- K.Coleman: target share 12.3% season (46 targets, 12 games), 7.0% last 4; air-yards share 22.1%.
- J.Cook: carry share 74.0% season (270 designed runs), 76.1% last 4.
- J.Allen: carry share 12.9% season (47 designed runs), 10.1% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Takeaways per game 1.23, T-14/32 (last 4: Takeaways per game 0.25, T-30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive play rate 10.2%, 3/32 (last 4: Explosive play rate 6.6%, 28/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/designed run allowed -0.013, 27/32 (last 4: EPA/designed run allowed +0.024, 24/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run defense: EPA/designed run allowed 27/32 for the season and 24/32 over the last 4.

## Prop-relevant notes
- Targets are spread (K.Shakir 24.2%, D.Moore 22.7% last 4); Cook's role is near total. Allen has 10 rushing touchdowns on designed runs, so goal-line runs split between them.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-19 20:20 ET, vs CHI (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/buffalo-bills.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../buffalo-bills.md` and its source list.
