# Atlanta Falcons — Current-Season Profile (2026)
_Data: data/atlanta-falcons.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (3-10). Last reviewed 2026-12-16._

Baseline: the October release profile `../atlanta-falcons.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 3-10; points per game 18.5 for, 25.6 against. Season EPA/play -0.064, 28/32 on offense and EPA/play allowed +0.040, 19/32 on defense; last 4: EPA/play -0.117, 29/32, EPA/play allowed +0.088, 23/32.
- 3-10 and the passing game has collapsed: EPA/dropback 31/32 for the season and the last 4, with M.Penix at -0.378 EPA/dropback on 72 last-4 dropbacks and A.Dalton taking 82.

## Offensive identity
- Passing: EPA/dropback -0.139, 31/32 (last 4: EPA/dropback -0.193, 31/32); Sack rate allowed 5.4%, 10/32.
- Running: EPA/designed run +0.005, 8/32 (last 4: EPA/designed run -0.022, 14/32); Success rate 42.6%, 23/32; Explosive play rate 9.0%, 9/32.
- Style: Pass rate over expected (pp) -5.1, 28/32, Offensive plays per game 61.8, 28/32 (last 4: Pass rate over expected (pp) -4.4, 21/32). Style ranks are hypotheses: game script and quarterback changes move both.
- The offense runs through B.Robinson (81.5% of last-4 carries, EPA/designed run 8/32 season) and D.London (31.7% of last-4 targets, 40.7% of air yards).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.087, 23/32 (last 4: EPA/dropback allowed +0.197, 26/32); Sack rate (defense) 5.2%, 27/32.
- Run defense: EPA/designed run allowed -0.031, 20/32 (last 4: EPA/designed run allowed -0.027, 15/32); Success rate allowed 46.2%, 22/32; Explosive play rate allowed 9.8%, 27/32; Takeaways per game 0.92, T-24/32.
- The defense gives up explosives (9.8%, 27/32; 11.2% last 4, 29/32) and barely pressures the passer (sack rate 3.7% last 4, 31/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- M.Penix: 282 dropbacks in 10 games, -0.095 EPA/dropback; last 4: 72 dropbacks, -0.378.
- A.Dalton: 82 dropbacks in 2 games, -0.045 EPA/dropback; last 4: 82 dropbacks, -0.045.
- C.Rush: 44 dropbacks in 2 games, -0.513 EPA/dropback; last 4: 0 dropbacks.
- D.London: target share 29.2% season (113 targets, 13 games), 31.7% last 4; air-yards share 40.7%.
- B.Robinson: target share 16.0% season (62 targets, 13 games), 15.5% last 4; air-yards share 1.0%.
- K.Pitts: target share 15.5% season (60 targets, 13 games), 16.2% last 4; air-yards share 13.2%.
- J.Dotson: target share 10.9% season (42 targets, 11 games), 7.0% last 4; air-yards share 21.9%.
- B.Robinson: carry share 73.4% season (235 designed runs), 81.5% last 4.
- Br.Robinson: carry share 16.6% season (53 designed runs), 0.0% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/dropback -0.139, 31/32 (last 4: EPA/dropback -0.193, 31/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Sack rate (defense) 5.2%, 27/32 (last 4: Sack rate (defense) 3.7%, 31/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Giveaways per game 1.77, T-30/32 (last 4: Giveaways per game 2.00, T-30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Ball security: 1.77 giveaways a game (T-30/32) for the season and 2.00 over the last 4.

## Prop-relevant notes
- Robinson's carry share is near total; London is the only receiver with a 25%+ share. Quarterback is the swing factor for London's yardage.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Quarterback: Penix and Dalton both played in the last 4 games; the Week 15 starter is UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, at WAS (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/atlanta-falcons.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../atlanta-falcons.md` and its source list.
