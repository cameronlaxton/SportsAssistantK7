# Carolina Panthers — Current-Season Profile (2026)
_Data: data/carolina-panthers.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (7-6). Last reviewed 2026-12-16._

Baseline: the October release profile `../carolina-panthers.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 7-6; points per game 27.8 for, 27.2 against. Season EPA/play +0.073, 7/32 on offense and EPA/play allowed +0.055, 23/32 on defense; last 4: EPA/play +0.193, 2/32, EPA/play allowed +0.112, 25/32.
- 7-6 with the league's best run game (EPA/designed run 1/32 season and last 4) and an offense that is 2/32 in EPA/play over the last 4.

## Offensive identity
- Passing: EPA/dropback +0.086, 11/32 (last 4: EPA/dropback +0.182, 5/32); Sack rate allowed 7.5%, 23/32.
- Running: EPA/designed run +0.045, 1/32 (last 4: EPA/designed run +0.196, 1/32); Success rate 45.0%, 14/32; Explosive play rate 9.4%, 6/32.
- Style: Pass rate over expected (pp) +1.6, 7/32, Offensive plays per game 68.0, 3/32 (last 4: Pass rate over expected (pp) -1.6, 18/32). Style ranks are hypotheses: game script and quarterback changes move both.
- C.Hubbard has 84.1% of last-4 carries; B.Young is efficient lately (+0.182 EPA/dropback last 4) with T.McMillan at 25.6% of targets and 34.8% of air yards.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.056, 17/32 (last 4: EPA/dropback allowed +0.075, 18/32); Sack rate (defense) 5.3%, 26/32.
- Run defense: EPA/designed run allowed -0.005, 29/32 (last 4: EPA/designed run allowed +0.170, 32/32); Success rate allowed 44.9%, 18/32; Explosive play rate allowed 8.1%, 13/32; Takeaways per game 1.46, 6/32.
- The run defense has fallen apart over the last 4 (EPA/designed run allowed +0.170, 32/32; explosive rate allowed 12.5%, 32/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- B.Young: 506 dropbacks in 13 games, +0.071 EPA/dropback; last 4: 139 dropbacks, +0.182.
- T.McMillan: target share 25.3% season (111 targets, 13 games), 25.6% last 4; air-yards share 34.8%.
- J.Coker: target share 18.5% season (81 targets, 12 games), 22.4% last 4; air-yards share 23.7%.
- T.Tremble: target share 11.4% season (50 targets, 13 games), 12.0% last 4; air-yards share 6.0%.
- C.Hubbard: target share 11.2% season (49 targets, 12 games), 10.4% last 4; air-yards share -1.9%.
- C.Hubbard: carry share 80.3% season (257 designed runs), 84.1% last 4.
- T.Etienne: carry share 6.6% season (21 designed runs), 7.1% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/designed run allowed -0.005, 29/32 (last 4: EPA/designed run allowed +0.170, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive play rate allowed 8.1%, 13/32 (last 4: Explosive play rate allowed 12.5%, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Sack rate (defense) 5.3%, 26/32 (last 4: Sack rate (defense) 7.3%, 13/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run defense and explosives allowed over the last 4, both 32/32.

## Prop-relevant notes
- Hubbard's volume and efficiency are both at the top of the league; McMillan and J.Coker (22.4% last 4) split the targets.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, vs CIN (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/carolina-panthers.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../carolina-panthers.md` and its source list.
