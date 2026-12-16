# Pittsburgh Steelers — Current-Season Profile (2026)
_Data: data/pittsburgh-steelers.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (8-5). Last reviewed 2026-12-16._

Baseline: the October release profile `../pittsburgh-steelers.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 8-5; points per game 20.2 for, 18.7 against. Season EPA/play -0.030, 25/32 on offense and EPA/play allowed -0.039, 6/32 on defense; last 4: EPA/play -0.125, 30/32, EPA/play allowed -0.112, 1/32.
- 8-5 on defense (EPA/play allowed 1/32 over the last 4); the offense has collapsed over the last 4 (EPA/play 30/32, EPA/designed run 32/32).

## Offensive identity
- Passing: EPA/dropback -0.053, 25/32 (last 4: EPA/dropback -0.024, 24/32); Sack rate allowed 7.3%, 22/32.
- Running: EPA/designed run -0.023, 14/32 (last 4: EPA/designed run -0.259, 32/32); Success rate 41.0%, 29/32; Explosive play rate 8.7%, 12/32.
- Style: Pass rate over expected (pp) -0.8, 16/32, Offensive plays per game 62.5, 22/32 (last 4: Pass rate over expected (pp) -7.5, 27/32). Style ranks are hypotheses: game script and quarterback changes move both.
- M.Rudolph took 77 of the last 4 games' dropbacks (+0.046) with A.Rodgers at 49 (-0.151); J.Warren carries 64.5% of last-4 runs.

## Defensive identity
- Pass defense: EPA/dropback allowed -0.014, 8/32 (last 4: EPA/dropback allowed -0.132, 2/32); Sack rate (defense) 6.8%, 14/32.
- Run defense: EPA/designed run allowed -0.109, 2/32 (last 4: EPA/designed run allowed -0.110, 6/32); Success rate allowed 42.9%, 10/32; Explosive play rate allowed 7.5%, 7/32; Takeaways per game 1.38, T-7/32.
- Top-2 against the run for the season (EPA/designed run allowed 2/32) and against the pass over the last 4 (2/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- A.Rodgers: 390 dropbacks in 10 games, -0.064 EPA/dropback; last 4: 49 dropbacks, -0.151.
- M.Rudolph: 81 dropbacks in 5 games, -0.013 EPA/dropback; last 4: 77 dropbacks, +0.046.
- D.Metcalf: target share 22.5% season (92 targets, 13 games), 19.1% last 4; air-yards share 40.5%.
- G.Bernard: target share 15.4% season (63 targets, 12 games), 16.4% last 4; air-yards share 13.5%.
- J.Warren: target share 13.7% season (56 targets, 13 games), 11.8% last 4; air-yards share -3.0%.
- P.Freiermuth: target share 13.2% season (54 targets, 13 games), 14.5% last 4; air-yards share 13.1%.
- J.Warren: carry share 63.5% season (186 designed runs), 64.5% last 4.
- R.Dowdle: carry share 25.6% season (75 designed runs), 25.8% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/designed run -0.023, 14/32 (last 4: EPA/designed run -0.259, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/play -0.030, 25/32 (last 4: EPA/play -0.125, 30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Success rate 41.0%, 29/32 (last 4: Success rate 35.6%, 30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run offense over the last 4: EPA/designed run -0.259 (32/32).

## Prop-relevant notes
- D.Metcalf leads targets (19.1% last 4) with 40.5% of air yards; G.Bernard is No. 2. Quarterback is the swing factor.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Quarterback split in the last 4 games (Rudolph 77, Rodgers 49 dropbacks); Week 15 starter UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, vs BAL (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/pittsburgh-steelers.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../pittsburgh-steelers.md` and its source list.
