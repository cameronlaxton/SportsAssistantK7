# New England Patriots — Current-Season Profile (2026)
_Data: data/new-england-patriots.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (7-6). Last reviewed 2026-12-16._

Baseline: the October release profile `../new-england-patriots.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 7-6; points per game 22.4 for, 22.0 against. Season EPA/play +0.025, 13/32 on offense and EPA/play allowed +0.014, 15/32 on defense; last 4: EPA/play -0.025, 23/32, EPA/play allowed -0.027, 11/32.
- 7-6; with D.Maye out the offense has fallen to 23/32 in EPA/play over the last 4 under T.DeVito (-0.133 EPA/dropback).

## Offensive identity
- Passing: EPA/dropback +0.067, 13/32 (last 4: EPA/dropback -0.074, 26/32); Sack rate allowed 7.8%, 24/32.
- Running: EPA/designed run -0.080, 22/32 (last 4: EPA/designed run -0.040, 20/32); Success rate 45.4%, 12/32; Explosive play rate 9.1%, 7/32.
- Style: Pass rate over expected (pp) +0.2, 13/32, Offensive plays per game 62.0, 24/32 (last 4: Pass rate over expected (pp) -1.7, 19/32). Style ranks are hypotheses: game script and quarterback changes move both.
- The line allows 12.1% sacks over the last 4 (30/32); R.Stevenson carries 59.3% of last-4 runs.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.074, 19/32 (last 4: EPA/dropback allowed +0.012, 14/32); Sack rate (defense) 6.6%, 16/32.
- Run defense: EPA/designed run allowed -0.086, 6/32 (last 4: EPA/designed run allowed -0.098, 7/32); Success rate allowed 44.0%, 14/32; Explosive play rate allowed 9.2%, 23/32; Takeaways per game 1.31, T-9/32.
- Strong against the run (EPA/designed run allowed 6/32) and taking the ball away (2.25 a game, T-1/32 last 4). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- D.Maye: 297 dropbacks in 10 games, +0.088 EPA/dropback; last 4: 5 dropbacks, +0.293.
- T.DeVito: 128 dropbacks in 6 games, -0.133 EPA/dropback; last 4: 119 dropbacks, -0.133.
- D.Douglas: target share 17.1% season (63 targets, 13 games), 16.5% last 4; air-yards share 18.9%.
- H.Henry: target share 14.4% season (53 targets, 13 games), 15.5% last 4; air-yards share 10.1%.
- M.Hollins: target share 13.3% season (49 targets, 9 games), 22.3% last 4; air-yards share 17.6%.
- R.Stevenson: target share 13.0% season (48 targets, 12 games), 15.5% last 4; air-yards share 0.2%.
- R.Stevenson: carry share 50.6% season (156 designed runs), 59.3% last 4.
- C.Kiner: carry share 25.3% season (78 designed runs), 30.8% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Sack rate allowed 7.8%, 24/32 (last 4: Sack rate allowed 12.1%, 30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Giveaways per game 1.77, T-30/32 (last 4: Giveaways per game 1.00, T-12/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Sack rate (defense) 6.6%, 16/32 (last 4: Sack rate (defense) 4.1%, 28/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass protection: sack rate allowed 12.1% (30/32) over the last 4.

## Prop-relevant notes
- Quarterback is unsettled: if B.Morton starts, all passing usage is unproven. M.Hollins leads last-4 targets (22.3%).
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- D.Maye is ruled out for Week 15; T.DeVito (ribs) did not practice Tuesday, and rookie B.Morton starts if DeVito can't (Mike Vrabel, via Yahoo Sports).
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-21 20:15 ET, at KC (nflverse schedule).

## Sources
- Yahoo Sports, "Fantasy Football Week 15 Injury Report", https://sports.yahoo.com/fantasy/articles/fantasy-football-week-15-injury-050931818.html, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/new-england-patriots.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../new-england-patriots.md` and its source list.
