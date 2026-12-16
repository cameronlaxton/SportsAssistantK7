# Indianapolis Colts — Current-Season Profile (2026)
_Data: data/indianapolis-colts.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (4-9). Last reviewed 2026-12-16._

Baseline: the October release profile `../indianapolis-colts.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 4-9; points per game 20.6 for, 25.5 against. Season EPA/play -0.078, 30/32 on offense and EPA/play allowed +0.019, 16/32 on defense; last 4: EPA/play -0.058, 26/32, EPA/play allowed -0.065, 6/32.
- 4-9; the passing game is 32/32 in EPA/dropback for the season, but A.Richardson has taken over (60 of the last 4 games' dropbacks, +0.074).

## Offensive identity
- Passing: EPA/dropback -0.155, 32/32 (last 4: EPA/dropback -0.101, 29/32); Sack rate allowed 6.5%, 17/32.
- Running: EPA/designed run +0.001, 9/32 (last 4: EPA/designed run -0.023, 16/32); Success rate 41.8%, 28/32; Explosive play rate 7.9%, 18/32.
- Style: Pass rate over expected (pp) -4.1, 26/32, Offensive plays per game 64.6, 14/32 (last 4: Pass rate over expected (pp) -8.7, 29/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Taylor carries 65.8% of last-4 runs; the offense leans on the run (PROE -8.7 last 4, 29/32).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.038, 16/32 (last 4: EPA/dropback allowed -0.089, 5/32); Sack rate (defense) 7.3%, 10/32.
- Run defense: EPA/designed run allowed -0.013, 28/32 (last 4: EPA/designed run allowed -0.079, 9/32); Success rate allowed 42.9%, 11/32; Explosive play rate allowed 10.2%, 32/32; Takeaways per game 0.85, T-26/32.
- Improved over the last 4 (EPA/play allowed 6/32, EPA/dropback allowed 5/32) after a middling season. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- D.Jones: 377 dropbacks in 11 games, -0.195 EPA/dropback; last 4: 52 dropbacks, -0.382.
- A.Richardson: 63 dropbacks in 4 games, +0.008 EPA/dropback; last 4: 60 dropbacks, +0.074.
- T.Warren: target share 19.6% season (76 targets, 11 games), 22.8% last 4; air-yards share 13.7%.
- K.Allen: target share 14.9% season (58 targets, 8 games), 0.0% last 4; air-yards share 15.2%.
- J.Downs: target share 14.7% season (57 targets, 9 games), 0.0% last 4; air-yards share 17.9%.
- J.Taylor: target share 13.7% season (53 targets, 13 games), 16.8% last 4; air-yards share -2.0%.
- J.Taylor: carry share 68.2% season (240 designed runs), 65.8% last 4.
- S.McGowan: carry share 16.5% season (58 designed runs), 12.5% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/dropback -0.155, 32/32 (last 4: EPA/dropback -0.101, 29/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive play rate allowed 10.2%, 32/32 (last 4: Explosive play rate allowed 10.7%, 27/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/play -0.078, 30/32 (last 4: EPA/play -0.058, 26/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive plays allowed: 10.2% (32/32) for the season.

## Prop-relevant notes
- T.Warren leads last-4 targets (22.8%); K.Allen and J.Downs have no last-4 targets. Richardson adds designed runs (15.0% of last-4 carries).
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Yahoo Sports' Week 15 start-sit lists Richardson as the starter against Tennessee.
- K.Allen and J.Downs: no recorded target in the last 4 games; status UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, at TEN (nflverse schedule).

## Sources
- Yahoo Sports, "Fantasy football Week 15 QB start-sit includes Cousins, Daniels, Goff, Richardson", https://sports.yahoo.com/fantasy/articles/fantasy-football-week-15-qb-154246924.html, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/indianapolis-colts.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../indianapolis-colts.md` and its source list.
