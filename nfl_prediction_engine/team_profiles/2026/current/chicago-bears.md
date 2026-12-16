# Chicago Bears — Current-Season Profile (2026)
_Data: data/chicago-bears.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (11-2). Last reviewed 2026-12-16._

Baseline: the October release profile `../chicago-bears.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 11-2; points per game 27.5 for, 20.3 against. Season EPA/play +0.046, 11/32 on offense and EPA/play allowed -0.034, 8/32 on defense; last 4: EPA/play +0.062, 9/32, EPA/play allowed -0.050, 9/32.
- 11-2 on a top-8 pass defense (EPA/dropback allowed 4/32 season, 3/32 last 4) and a league-high 69.4 plays a game.

## Offensive identity
- Passing: EPA/dropback +0.072, 12/32 (last 4: EPA/dropback +0.065, 12/32); Sack rate allowed 5.7%, 13/32.
- Running: EPA/designed run -0.018, 12/32 (last 4: EPA/designed run +0.013, 7/32); Success rate 46.2%, 8/32; Explosive play rate 8.6%, 14/32.
- Style: Pass rate over expected (pp) +0.5, 12/32, Offensive plays per game 69.4, 1/32 (last 4: Pass rate over expected (pp) -0.8, 15/32). Style ranks are hypotheses: game script and quarterback changes move both.
- C.Williams (+0.095 EPA/dropback) leads an average-to-good passing game; the backfield has shifted toward K.Monangai (47.6% of last-4 carries vs D.Swift's 33.0%).

## Defensive identity
- Pass defense: EPA/dropback allowed -0.062, 4/32 (last 4: EPA/dropback allowed -0.130, 3/32); Sack rate (defense) 7.7%, 7/32.
- Run defense: EPA/designed run allowed -0.017, 26/32 (last 4: EPA/designed run allowed +0.045, 26/32); Success rate allowed 42.0%, 7/32; Explosive play rate allowed 8.5%, 21/32; Takeaways per game 1.23, T-14/32.
- The run defense is the soft side (EPA/designed run allowed 26/32 season and last 4). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- C.Williams: 343 dropbacks in 10 games, +0.095 EPA/dropback; last 4: 134 dropbacks, +0.059.
- T.Bagent: 67 dropbacks in 3 games, -0.067 EPA/dropback; last 4: 0 dropbacks.
- C.Keenum: 55 dropbacks in 2 games, -0.060 EPA/dropback; last 4: 0 dropbacks.
- L.Burden: target share 21.2% season (87 targets, 13 games), 17.9% last 4; air-yards share 18.8%.
- R.Odunze: target share 18.8% season (77 targets, 13 games), 22.2% last 4; air-yards share 36.8%.
- K.Raymond: target share 14.9% season (61 targets, 13 games), 17.1% last 4; air-yards share 13.0%.
- C.Loveland: target share 14.9% season (61 targets, 11 games), 3.4% last 4; air-yards share 12.2%.
- D.Swift: carry share 50.7% season (189 designed runs), 33.0% last 4.
- K.Monangai: carry share 29.2% season (109 designed runs), 47.6% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Giveaways per game 1.62, 27/32 (last 4: Giveaways per game 1.00, T-12/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/designed run allowed -0.017, 26/32 (last 4: EPA/designed run allowed +0.045, 26/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Run defense: EPA/designed run allowed 26/32 for the season and the last 4.

## Prop-relevant notes
- Backfield split moving toward Monangai; R.Odunze leads last-4 targets (22.2%) with C.Loveland down to 3.4%.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- C.Loveland's Week 15 status was in the news entering the week (The Big Lead, Dec 2026); UNVERIFIED until the official report.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-19 20:20 ET, at BUF (nflverse schedule).

## Sources
- The Big Lead, "Trevor Lawrence, Colston Loveland & more injury updates entering NFL Week 15", https://www.thebiglead.com/trevor-lawrence-colston-loveland-injury-updates-entering-nfl-week-15/, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/chicago-bears.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../chicago-bears.md` and its source list.
