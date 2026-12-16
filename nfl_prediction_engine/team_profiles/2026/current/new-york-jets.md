# New York Jets — Current-Season Profile (2026)
_Data: data/new-york-jets.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (4-9). Last reviewed 2026-12-16._

Baseline: the October release profile `../new-york-jets.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 4-9; points per game 20.5 for, 24.2 against. Season EPA/play +0.002, 19/32 on offense and EPA/play allowed +0.059, 24/32 on defense; last 4: EPA/play -0.004, 21/32, EPA/play allowed +0.049, 17/32.
- 4-9 with an average offense and a defense that gets home (sack rate 8.1%, 2/32; 10.5% last 4, 3/32).

## Offensive identity
- Passing: EPA/dropback +0.032, 18/32 (last 4: EPA/dropback -0.016, 23/32); Sack rate allowed 8.0%, 25/32.
- Running: EPA/designed run -0.059, 19/32 (last 4: EPA/designed run -0.022, 13/32); Success rate 45.5%, 11/32; Explosive play rate 8.8%, 11/32.
- Style: Pass rate over expected (pp) -3.8, 25/32, Offensive plays per game 61.8, T-26/32 (last 4: Pass rate over expected (pp) -6.0, 24/32). Style ranks are hypotheses: game script and quarterback changes move both.
- G.Smith (+0.043 EPA/dropback) and a run-leaning plan (PROE -3.8, 25/32); B.Allen and B.Hall split last-4 carries evenly (47.7% each).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.089, 24/32 (last 4: EPA/dropback allowed -0.027, 9/32); Sack rate (defense) 8.1%, 2/32.
- Run defense: EPA/designed run allowed -0.026, 22/32 (last 4: EPA/designed run allowed +0.109, 31/32); Success rate allowed 47.5%, 28/32; Explosive play rate allowed 8.5%, T-19/32; Takeaways per game 1.00, T-21/32.
- The run defense has fallen to 31/32 over the last 4 (EPA/designed run allowed +0.109). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- G.Smith: 408 dropbacks in 13 games, +0.043 EPA/dropback; last 4: 107 dropbacks, +0.022.
- C.Klubnik: 23 dropbacks in 1 games, -0.350 EPA/dropback; last 4: 23 dropbacks, -0.350.
- G.Wilson: target share 25.3% season (96 targets, 12 games), 27.1% last 4; air-yards share 35.3%.
- A.Mitchell: target share 14.5% season (55 targets, 9 games), 17.8% last 4; air-yards share 32.3%.
- K.Sadiq: target share 10.6% season (40 targets, 13 games), 7.6% last 4; air-yards share 6.4%.
- M.Taylor: target share 10.6% season (40 targets, 10 games), 11.9% last 4; air-yards share 10.2%.
- B.Allen: carry share 53.6% season (173 designed runs), 47.7% last 4.
- B.Hall: carry share 36.8% season (119 designed runs), 47.7% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/designed run allowed -0.026, 22/32 (last 4: EPA/designed run allowed +0.109, 31/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Success rate allowed 47.5%, 28/32 (last 4: Success rate allowed 43.5%, 13/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Sack rate allowed 8.0%, 25/32 (last 4: Sack rate allowed 5.9%, 13/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run defense over the last 4: EPA/designed run allowed +0.109 (31/32).

## Prop-relevant notes
- G.Wilson holds 27.1% of last-4 targets and 35.3% of air yards; A.Mitchell is No. 2 (17.8%).
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 16:05 ET, at ARI (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/new-york-jets.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../new-york-jets.md` and its source list.
