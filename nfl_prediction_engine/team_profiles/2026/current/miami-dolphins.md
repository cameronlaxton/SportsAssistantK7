# Miami Dolphins — Current-Season Profile (2026)
_Data: data/miami-dolphins.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (1-12). Last reviewed 2026-12-16._

Baseline: the October release profile `../miami-dolphins.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 1-12; points per game 15.5 for, 26.4 against. Season EPA/play -0.074, 29/32 on offense and EPA/play allowed +0.072, 27/32 on defense; last 4: EPA/play -0.127, 31/32, EPA/play allowed +0.080, 22/32.
- 1-12, near the bottom on offense (EPA/play 29/32 season, 31/32 last 4) with K.McCord at -0.196 EPA/dropback over the last 4.

## Offensive identity
- Passing: EPA/dropback -0.087, 28/32 (last 4: EPA/dropback -0.190, 30/32); Sack rate allowed 8.8%, 28/32.
- Running: EPA/designed run -0.100, 25/32 (last 4: EPA/designed run -0.106, 27/32); Success rate 38.2%, 31/32; Explosive play rate 7.6%, 27/32.
- Style: Pass rate over expected (pp) -8.7, 32/32, Offensive plays per game 61.7, T-29/32 (last 4: Pass rate over expected (pp) -5.8, 23/32). Style ranks are hypotheses: game script and quarterback changes move both.
- The league's most run-leaning offense (PROE -8.7, 32/32) without the efficiency to support it (EPA/designed run 25/32).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.161, 28/32 (last 4: EPA/dropback allowed +0.160, 24/32); Sack rate (defense) 5.0%, 30/32.
- Run defense: EPA/designed run allowed -0.034, 17/32 (last 4: EPA/designed run allowed -0.037, 12/32); Success rate allowed 48.1%, 29/32; Explosive play rate allowed 9.8%, 29/32; Takeaways per game 1.00, T-21/32.
- Bottom-five against the pass (EPA/dropback allowed 28/32) and on explosives (29/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- M.Willis: 232 dropbacks in 8 games, -0.093 EPA/dropback; last 4: 0 dropbacks.
- K.McCord: 190 dropbacks in 5 games, -0.219 EPA/dropback; last 4: 154 dropbacks, -0.196.
- C.Douglas: target share 17.3% season (64 targets, 10 games), 21.3% last 4; air-yards share 24.7%.
- M.Washington: target share 15.9% season (59 targets, 11 games), 5.9% last 4; air-yards share 18.3%.
- G.Dulcich: target share 15.6% season (58 targets, 12 games), 16.2% last 4; air-yards share 10.2%.
- C.Bell: target share 12.1% season (45 targets, 12 games), 14.7% last 4; air-yards share 18.2%.
- O.Gordon: carry share 53.8% season (161 designed runs), 40.0% last 4.
- J.Wright: carry share 15.1% season (45 designed runs), 23.5% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/play -0.074, 29/32 (last 4: EPA/play -0.127, 31/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Success rate 38.2%, 31/32 (last 4: Success rate 35.2%, 31/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/dropback -0.087, 28/32 (last 4: EPA/dropback -0.190, 30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass defense: EPA/dropback allowed +0.161 (28/32) for the season.

## Prop-relevant notes
- C.Douglas leads last-4 targets (21.3%); M.Washington has fallen to 5.9%. O.Gordon leads the backfield; D.Achane has no last-4 carries.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- D.Achane: no carry in the last 4 games; status UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, at GB (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/miami-dolphins.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../miami-dolphins.md` and its source list.
