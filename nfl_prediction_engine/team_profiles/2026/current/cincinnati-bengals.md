# Cincinnati Bengals — Current-Season Profile (2026)
_Data: data/cincinnati-bengals.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (9-4). Last reviewed 2026-12-16._

Baseline: the October release profile `../cincinnati-bengals.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 9-4; points per game 27.5 for, 20.8 against. Season EPA/play +0.110, 5/32 on offense and EPA/play allowed +0.012, 13/32 on defense; last 4: EPA/play -0.009, 22/32, EPA/play allowed +0.009, 15/32.
- 9-4 on the league's most pass-heavy offense (PROE +10.1, 1/32), but the last 4 are a slump: EPA/play 5/32 season vs 22/32 last 4.

## Offensive identity
- Passing: EPA/dropback +0.185, 3/32 (last 4: EPA/dropback +0.026, 15/32); Sack rate allowed 5.4%, 9/32.
- Running: EPA/designed run -0.075, 20/32 (last 4: EPA/designed run -0.168, 31/32); Success rate 49.6%, 4/32; Explosive play rate 8.7%, 13/32.
- Style: Pass rate over expected (pp) +10.1, 1/32, Offensive plays per game 63.5, 17/32 (last 4: Pass rate over expected (pp) +9.0, 1/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Burrow is at +0.180 EPA/dropback for the season but +0.015 over the last 4; the run game is weak (EPA/designed run 31/32 last 4).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.028, 15/32 (last 4: EPA/dropback allowed +0.050, 17/32); Sack rate (defense) 6.9%, 13/32.
- Run defense: EPA/designed run allowed -0.036, 16/32 (last 4: EPA/designed run allowed -0.091, 8/32); Success rate allowed 45.8%, 19/32; Explosive play rate allowed 9.5%, 24/32; Takeaways per game 1.31, T-9/32.
- Middle of the pack (EPA/play allowed 13/32) and prone to explosives (9.5%, 24/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.Burrow: 503 dropbacks in 13 games, +0.180 EPA/dropback; last 4: 148 dropbacks, +0.015.
- J.Chase: target share 28.5% season (132 targets, 13 games), 34.4% last 4; air-yards share 40.0%.
- T.Higgins: target share 17.9% season (83 targets, 11 games), 6.9% last 4; air-yards share 29.5%.
- C.Brown: target share 16.0% season (74 targets, 13 games), 15.3% last 4; air-yards share -0.6%.
- M.Gesicki: target share 8.9% season (41 targets, 12 games), 9.9% last 4; air-yards share 11.9%.
- C.Brown: carry share 57.4% season (152 designed runs), 46.4% last 4.
- S.Perine: carry share 32.1% season (85 designed runs), 39.3% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/designed run -0.075, 20/32 (last 4: EPA/designed run -0.168, 31/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive play rate allowed 9.5%, 24/32 (last 4: Explosive play rate allowed 10.6%, 26/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run game: EPA/designed run -0.168 (31/32) over the last 4.

## Prop-relevant notes
- J.Chase dominates (34.4% of last-4 targets, 40.0% of air yards); T.Higgins dropped to 6.9% of last-4 targets, so check his status. C.Brown and S.Perine split carries 46/39 over the last 4.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- T.Higgins has only 9 targets over the last 4 games; status UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, at CAR (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/cincinnati-bengals.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../cincinnati-bengals.md` and its source list.
