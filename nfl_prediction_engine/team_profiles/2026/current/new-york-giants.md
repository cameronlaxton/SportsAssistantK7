# New York Giants — Current-Season Profile (2026)
_Data: data/new-york-giants.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (7-5-1). Last reviewed 2026-12-16._

Baseline: the October release profile `../new-york-giants.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 7-5-1; points per game 22.5 for, 24.2 against. Season EPA/play +0.019, 15/32 on offense and EPA/play allowed +0.042, 20/32 on defense; last 4: EPA/play +0.006, 18/32, EPA/play allowed +0.118, 27/32.
- 7-5-1; J.McCarthy has taken the last 4 games' dropbacks (134, +0.014); the defense slipped to 27/32 in EPA/play allowed over the last 4.

## Offensive identity
- Passing: EPA/dropback +0.046, 16/32 (last 4: EPA/dropback -0.012, 21/32); Sack rate allowed 8.2%, 27/32.
- Running: EPA/designed run -0.077, 21/32 (last 4: EPA/designed run -0.060, 23/32); Success rate 43.3%, 19/32; Explosive play rate 7.7%, 23/32.
- Style: Pass rate over expected (pp) -2.0, 21/32, Offensive plays per game 65.8, 10/32 (last 4: Pass rate over expected (pp) +2.8, 8/32). Style ranks are hypotheses: game script and quarterback changes move both.
- Middle of the pack across the board; M.Nabers (26.6%) and I.Likely (22.6%) lead last-4 targets.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.080, 21/32 (last 4: EPA/dropback allowed +0.207, 27/32); Sack rate (defense) 5.4%, 24/32.
- Run defense: EPA/designed run allowed -0.056, 11/32 (last 4: EPA/designed run allowed -0.026, 16/32); Success rate allowed 44.4%, 16/32; Explosive play rate allowed 8.3%, 15/32; Takeaways per game 1.08, T-18/32.
- Pass defense has regressed: EPA/dropback allowed 27/32 over the last 4 vs 21/32 for the season. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.McCarthy: 245 dropbacks in 8 games, +0.047 EPA/dropback; last 4: 134 dropbacks, +0.014.
- J.Winston: 186 dropbacks in 9 games, -0.108 EPA/dropback; last 4: 3 dropbacks, -2.567.
- J.Dart: 36 dropbacks in 2 games, +0.493 EPA/dropback; last 4: 0 dropbacks.
- M.Nabers: target share 28.3% season (119 targets, 13 games), 26.6% last 4; air-yards share 32.3%.
- I.Likely: target share 25.9% season (109 targets, 13 games), 22.6% last 4; air-yards share 19.6%.
- M.Fields: target share 15.0% season (63 targets, 13 games), 19.4% last 4; air-yards share 22.4%.
- D.Mooney: target share 10.2% season (43 targets, 13 games), 9.7% last 4; air-yards share 17.7%.
- C.Skattebo: carry share 47.7% season (154 designed runs), 44.7% last 4.
- D.Singletary: carry share 18.9% season (61 designed runs), 24.7% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Sack rate allowed 8.2%, 27/32 (last 4: Sack rate allowed 8.3%, 22/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/play allowed +0.042, 20/32 (last 4: EPA/play allowed +0.118, 27/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/dropback allowed +0.080, 21/32 (last 4: EPA/dropback allowed +0.207, 27/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass protection: sack rate allowed 8.2% (27/32) for the season.

## Prop-relevant notes
- C.Skattebo leads the backfield (44.7% of last-4 carries). Sources disagree on J.Dart (see Availability).
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- J.Dart: one source lists him out for the season (knee) while an SI fantasy column treats him as a Week 15 starter; he has no dropback in the last 4 games here. Status UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, vs CLE (nflverse schedule).

## Sources
- Yahoo Sports, "Fantasy Football Week 15 Injury Report", https://sports.yahoo.com/fantasy/articles/fantasy-football-week-15-injury-050931818.html, read 2026-12-16.
- Sports Illustrated, "Jaxson Dart Leads Week 15 Fantasy Football Must-Start Quarterbacks", https://www.si.com/onsi/fantasy/start-em-sit-em/week-15-fantasy-football-quarterback-start-em-trust-jaxson-dart, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/new-york-giants.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../new-york-giants.md` and its source list.
