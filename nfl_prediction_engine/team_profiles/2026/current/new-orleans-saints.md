# New Orleans Saints — Current-Season Profile (2026)
_Data: data/new-orleans-saints.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (3-10). Last reviewed 2026-12-16._

Baseline: the October release profile `../new-orleans-saints.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 3-10; points per game 21.5 for, 27.8 against. Season EPA/play -0.021, 23/32 on offense and EPA/play allowed +0.075, 28/32 on defense; last 4: EPA/play -0.028, 24/32, EPA/play allowed +0.124, 28/32.
- 3-10; one of the league's worst run games (EPA/designed run 30/32) and a pass defense that has fallen to 28/32 over the last 4.

## Offensive identity
- Passing: EPA/dropback +0.011, 22/32 (last 4: EPA/dropback -0.014, 22/32); Sack rate allowed 6.9%, 18/32.
- Running: EPA/designed run -0.128, 30/32 (last 4: EPA/designed run -0.114, 28/32); Success rate 42.6%, 24/32; Explosive play rate 6.8%, 30/32.
- Style: Pass rate over expected (pp) +0.2, 14/32, Offensive plays per game 67.9, 4/32 (last 4: Pass rate over expected (pp) -4.8, 22/32). Style ranks are hypotheses: game script and quarterback changes move both.
- T.Shough has the season's volume (454 dropbacks) but S.Rattler took 67 last-4 dropbacks; T.Etienne leads the backfield (57.7% last 4).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.103, 26/32 (last 4: EPA/dropback allowed +0.213, 28/32); Sack rate (defense) 7.5%, 8/32.
- Run defense: EPA/designed run allowed +0.006, 31/32 (last 4: EPA/designed run allowed +0.002, 19/32); Success rate allowed 46.3%, 24/32; Explosive play rate allowed 9.7%, 26/32; Takeaways per game 0.77, T-29/32.
- Bottom-five on EPA/play allowed (28/32) and run defense (31/32 season). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- T.Shough: 454 dropbacks in 11 games, -0.018 EPA/dropback; last 4: 88 dropbacks, -0.098.
- S.Rattler: 67 dropbacks in 3 games, +0.053 EPA/dropback; last 4: 67 dropbacks, +0.053.
- C.Olave: target share 28.6% season (132 targets, 13 games), 33.8% last 4; air-yards share 49.7%.
- D.Vele: target share 16.9% season (78 targets, 13 games), 18.0% last 4; air-yards share 20.0%.
- J.Johnson: target share 11.5% season (53 targets, 12 games), 8.3% last 4; air-yards share 7.9%.
- A.Kamara: target share 8.9% season (41 targets, 12 games), 4.5% last 4; air-yards share 0.9%.
- T.Etienne: carry share 31.5% season (95 designed runs), 57.7% last 4.
- K.Miller: carry share 18.9% season (57 designed runs), 0.0% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/designed run allowed +0.006, 31/32 (last 4: EPA/designed run allowed +0.002, 19/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/designed run -0.128, 30/32 (last 4: EPA/designed run -0.114, 28/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive play rate 6.8%, 30/32 (last 4: Explosive play rate 8.9%, 10/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run defense: EPA/designed run allowed +0.006 (31/32) for the season.

## Prop-relevant notes
- C.Olave dominates (33.8% of last-4 targets, 49.7% of air yards). Quarterback split matters for his yardage.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Quarterback split in the last 4 games (Shough 88 dropbacks, Rattler 67); Week 15 starter UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, at TB (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/new-orleans-saints.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../new-orleans-saints.md` and its source list.
