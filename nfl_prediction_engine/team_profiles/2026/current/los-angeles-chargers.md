# Los Angeles Chargers — Current-Season Profile (2026)
_Data: data/los-angeles-chargers.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (2-11). Last reviewed 2026-12-16._

Baseline: the October release profile `../los-angeles-chargers.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 2-11; points per game 17.8 for, 26.1 against. Season EPA/play -0.095, 32/32 on offense and EPA/play allowed +0.046, 22/32 on defense; last 4: EPA/play +0.035, 14/32, EPA/play allowed +0.091, 24/32.
- 2-11 but better lately: EPA/play 32/32 for the season vs 14/32 over the last 4, with J.Herbert at +0.135 EPA/dropback on 87 last-4 dropbacks.

## Offensive identity
- Passing: EPA/dropback -0.112, 30/32 (last 4: EPA/dropback +0.038, 14/32); Sack rate allowed 10.0%, 32/32.
- Running: EPA/designed run -0.123, 29/32 (last 4: EPA/designed run -0.038, 19/32); Success rate 40.2%, 30/32; Explosive play rate 7.6%, 25/32.
- Style: Pass rate over expected (pp) -8.3, 31/32, Offensive plays per game 63.5, 16/32 (last 4: Pass rate over expected (pp) -7.4, 26/32). Style ranks are hypotheses: game script and quarterback changes move both.
- The line is the league's worst at protecting (sack rate 10.0%, 32/32); O.Hampton carries 73.9% of last-4 runs.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.094, 25/32 (last 4: EPA/dropback allowed +0.187, 25/32); Sack rate (defense) 5.7%, 21/32.
- Run defense: EPA/designed run allowed -0.017, 25/32 (last 4: EPA/designed run allowed +0.003, 20/32); Success rate allowed 44.3%, 15/32; Explosive play rate allowed 8.4%, 17/32; Takeaways per game 1.23, T-14/32.
- Below average against the pass (EPA/dropback allowed 25/32 season and last 4). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.Herbert: 372 dropbacks in 12 games, -0.132 EPA/dropback; last 4: 87 dropbacks, +0.135.
- D.Uiagalelei: 42 dropbacks in 2 games, -0.267 EPA/dropback; last 4: 35 dropbacks, -0.344.
- L.McConkey: target share 15.2% season (54 targets, 10 games), 28.8% last 4; air-yards share 20.8%.
- T.Harris: target share 14.9% season (53 targets, 11 games), 12.5% last 4; air-yards share 18.5%.
- Q.Johnston: target share 13.5% season (48 targets, 12 games), 16.3% last 4; air-yards share 23.4%.
- O.Gadsden: target share 9.9% season (35 targets, 12 games), 3.8% last 4; air-yards share 9.2%.
- O.Hampton: carry share 60.0% season (192 designed runs), 73.9% last 4.
- K.Mitchell: carry share 16.6% season (53 designed runs), 4.3% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/play -0.095, 32/32 (last 4: EPA/play +0.035, 14/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Sack rate allowed 10.0%, 32/32 (last 4: Sack rate allowed 9.4%, 27/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Giveaways per game 1.85, 32/32 (last 4: Giveaways per game 1.50, T-22/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass protection: sack rate allowed 10.0% (32/32) for the season.

## Prop-relevant notes
- L.McConkey holds 28.8% of last-4 targets; Q.Johnston 16.3%. D.Uiagalelei also took 35 last-4 dropbacks, so Herbert's availability matters. Thursday game on 4 days' rest.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Quarterback split in the last 4 games (Herbert 87 dropbacks, Uiagalelei 35); Week 15 starter UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-17 20:15 ET, vs SF (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/los-angeles-chargers.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../los-angeles-chargers.md` and its source list.
