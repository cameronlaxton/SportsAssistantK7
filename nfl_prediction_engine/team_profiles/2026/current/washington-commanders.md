# Washington Commanders — Current-Season Profile (2026)
_Data: data/washington-commanders.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (6-6-1). Last reviewed 2026-12-16._

Baseline: the October release profile `../washington-commanders.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 6-6-1; points per game 22.1 for, 23.5 against. Season EPA/play +0.007, 18/32 on offense and EPA/play allowed +0.026, 18/32 on defense; last 4: EPA/play +0.034, 15/32, EPA/play allowed -0.007, 13/32.
- 6-6-1; the run game is surging (EPA/designed run 2/32 over the last 4) while J.Daniels' passing has dipped (-0.133 EPA/dropback last 4).

## Offensive identity
- Passing: EPA/dropback +0.016, 21/32 (last 4: EPA/dropback -0.001, 19/32); Sack rate allowed 6.3%, 15/32.
- Running: EPA/designed run -0.021, 13/32 (last 4: EPA/designed run +0.102, 2/32); Success rate 43.6%, 18/32; Explosive play rate 7.9%, 19/32.
- Style: Pass rate over expected (pp) +0.1, 15/32, Offensive plays per game 62.7, 20/32 (last 4: Pass rate over expected (pp) -1.4, 16/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Croskey-Merritt carries 62.2% of last-4 runs; T.McLaurin has no last-4 targets.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.072, 18/32 (last 4: EPA/dropback allowed +0.082, 19/32); Sack rate (defense) 4.6%, 32/32.
- Run defense: EPA/designed run allowed -0.079, 8/32 (last 4: EPA/designed run allowed -0.161, 3/32); Success rate allowed 45.9%, 20/32; Explosive play rate allowed 6.7%, 4/32; Takeaways per game 1.54, 5/32.
- Strong against the run lately (EPA/designed run allowed 3/32 last 4) and limits explosives (4/32), with the league's lowest sack rate (32/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.Daniels: 321 dropbacks in 11 games, -0.046 EPA/dropback; last 4: 92 dropbacks, -0.133.
- M.Mariota: 80 dropbacks in 4 games, +0.093 EPA/dropback; last 4: 26 dropbacks, +0.070.
- A.Kaliakmanis: 34 dropbacks in 1 games, -0.249 EPA/dropback; last 4: 0 dropbacks.
- S.Diggs: target share 21.1% season (82 targets, 12 games), 21.7% last 4; air-yards share 19.7%.
- C.Okonkwo: target share 16.2% season (63 targets, 11 games), 22.6% last 4; air-yards share 13.0%.
- A.Williams: target share 14.4% season (56 targets, 11 games), 14.2% last 4; air-yards share 16.3%.
- T.Burks: target share 8.7% season (34 targets, 11 games), 8.5% last 4; air-yards share 19.1%.
- J.Croskey-Merritt: carry share 42.0% season (123 designed runs), 62.2% last 4.
- R.White: carry share 25.3% season (74 designed runs), 10.0% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Sack rate (defense) 4.6%, 32/32 (last 4: Sack rate (defense) 3.9%, 29/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass rush: sack rate 4.6% (32/32) for the season.

## Prop-relevant notes
- S.Diggs (21.7%) and C.Okonkwo (22.6%) lead last-4 targets without McLaurin.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- T.McLaurin: no recorded target in the last 4 games; status UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, vs ATL (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/washington-commanders.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../washington-commanders.md` and its source list.
