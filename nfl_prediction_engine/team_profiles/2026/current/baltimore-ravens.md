# Baltimore Ravens — Current-Season Profile (2026)
_Data: data/baltimore-ravens.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (4-9). Last reviewed 2026-12-16._

Baseline: the October release profile `../baltimore-ravens.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 4-9; points per game 22.8 for, 27.2 against. Season EPA/play +0.010, 17/32 on offense and EPA/play allowed +0.045, 21/32 on defense; last 4: EPA/play +0.028, 16/32, EPA/play allowed +0.072, 20/32.
- 4-9 with four different starting quarterbacks; L.Jackson (+0.301 EPA/dropback on 102 dropbacks) has not recorded a dropback in the last 4 games, where J.Brissett took all 145.

## Offensive identity
- Passing: EPA/dropback +0.021, 19/32 (last 4: EPA/dropback -0.003, 20/32); Sack rate allowed 6.4%, 16/32.
- Running: EPA/designed run -0.028, 15/32 (last 4: EPA/designed run +0.013, 8/32); Success rate 44.9%, 15/32; Explosive play rate 9.0%, 8/32.
- Style: Pass rate over expected (pp) -3.3, 24/32, Offensive plays per game 61.7, T-29/32 (last 4: Pass rate over expected (pp) +1.0, 11/32). Style ranks are hypotheses: game script and quarterback changes move both.
- D.Henry still carries 63.0% of last-4 designed runs; the passing game is average with Brissett (EPA/dropback 20/32 last 4) but explosive play rate rose to 11.2% (2/32) over the last 4.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.076, 20/32 (last 4: EPA/dropback allowed +0.117, 21/32); Sack rate (defense) 7.3%, 9/32.
- Run defense: EPA/designed run allowed -0.031, 21/32 (last 4: EPA/designed run allowed -0.029, 14/32); Success rate allowed 46.3%, 23/32; Explosive play rate allowed 7.8%, 11/32; Takeaways per game 0.77, T-29/32.
- The pass rush has come alive (sack rate 11.7%, 2/32 last 4) but takeaways have dried up (0.25 a game, T-30/32 last 4) and success rate allowed is 29/32 over the last 4. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.Brissett: 145 dropbacks in 4 games, +0.000 EPA/dropback; last 4: 145 dropbacks, +0.000.
- T.Huntley: 122 dropbacks in 5 games, -0.026 EPA/dropback; last 4: 0 dropbacks.
- L.Jackson: 102 dropbacks in 5 games, +0.301 EPA/dropback; last 4: 0 dropbacks.
- Z.Flowers: target share 26.2% season (98 targets, 12 games), 25.6% last 4; air-yards share 26.5%.
- M.Andrews: target share 16.0% season (60 targets, 13 games), 12.0% last 4; air-yards share 13.9%.
- J.Hill: target share 12.3% season (46 targets, 12 games), 13.5% last 4; air-yards share -3.0%.
- R.Bateman: target share 11.5% season (43 targets, 12 games), 9.0% last 4; air-yards share 22.0%.
- D.Henry: carry share 70.9% season (234 designed runs), 63.0% last 4.
- J.Hill: carry share 16.4% season (54 designed runs), 22.8% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Giveaways per game 1.38, T-20/32 (last 4: Giveaways per game 2.00, T-30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Takeaways per game 0.77, T-29/32 (last 4: Takeaways per game 0.25, T-30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Success rate allowed 46.3%, 23/32 (last 4: Success rate allowed 48.9%, 29/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Opponents stay on schedule: success rate allowed 48.9% (29/32) over the last 4.

## Prop-relevant notes
- Z.Flowers holds 25.6% of last-4 targets; J.Hill has taken 22.8% of last-4 carries alongside Henry. Henry's touchdown volume (12) is the stable piece.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- L.Jackson's Week 15 status is UNVERIFIED; ESPN's Week 15 power rankings note Baltimore has used four starting quarterbacks.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, at PIT (nflverse schedule).

## Sources
- ESPN NFL Power Rankings Week 15 (2026), https://espn.com/nfl/story/_/id/50783370/nfl-power-rankings-week-15-most-shocking-rankings-stats, read 2026-12-16: four starting quarterbacks in 2026.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/baltimore-ravens.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../baltimore-ravens.md` and its source list.
