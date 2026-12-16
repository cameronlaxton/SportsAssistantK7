# Tennessee Titans — Current-Season Profile (2026)
_Data: data/tennessee-titans.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (2-11). Last reviewed 2026-12-16._

Baseline: the October release profile `../tennessee-titans.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 2-11; points per game 20.6 for, 29.1 against. Season EPA/play -0.006, 21/32 on offense and EPA/play allowed +0.116, 31/32 on defense; last 4: EPA/play +0.087, 6/32, EPA/play allowed +0.211, 31/32.
- 2-11 with the league's worst pass defense (EPA/dropback allowed 32/32 season and last 4); the offense improved over the last 4 (EPA/play 6/32).

## Offensive identity
- Passing: EPA/dropback -0.004, 23/32 (last 4: EPA/dropback +0.144, 7/32); Sack rate allowed 5.7%, 14/32.
- Running: EPA/designed run -0.047, 17/32 (last 4: EPA/designed run -0.028, 17/32); Success rate 46.1%, 9/32; Explosive play rate 6.8%, 29/32.
- Style: Pass rate over expected (pp) -4.5, 27/32, Offensive plays per game 61.8, T-26/32 (last 4: Pass rate over expected (pp) -7.7, 28/32). Style ranks are hypotheses: game script and quarterback changes move both.
- C.Ward at +0.105 EPA/dropback over the last 4; T.Pollard carries 85.7% of last-4 runs.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.218, 32/32 (last 4: EPA/dropback allowed +0.308, 32/32); Sack rate (defense) 5.4%, 25/32.
- Run defense: EPA/designed run allowed -0.032, 19/32 (last 4: EPA/designed run allowed +0.053, 27/32); Success rate allowed 49.3%, 30/32; Explosive play rate allowed 9.8%, 28/32; Takeaways per game 1.00, T-21/32.
- Last in success rate allowed and sack rate over the last 4 (32/32 both). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- C.Ward: 445 dropbacks in 13 games, -0.039 EPA/dropback; last 4: 142 dropbacks, +0.105.
- C.Tate: target share 21.2% season (85 targets, 11 games), 26.8% last 4; air-yards share 38.2%.
- W.Robinson: target share 13.5% season (54 targets, 9 games), 0.0% last 4; air-yards share 12.3%.
- G.Helm: target share 12.5% season (50 targets, 12 games), 14.2% last 4; air-yards share 10.5%.
- E.Ayomanor: target share 12.2% season (49 targets, 13 games), 10.2% last 4; air-yards share 17.9%.
- T.Pollard: carry share 79.9% season (238 designed runs), 85.7% last 4.
- T.Spears: carry share 7.4% season (22 designed runs), 0.0% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Explosive play rate 6.8%, 29/32 (last 4: Explosive play rate 5.9%, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/dropback allowed +0.218, 32/32 (last 4: EPA/dropback allowed +0.308, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Success rate allowed 49.3%, 30/32 (last 4: Success rate allowed 54.2%, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass defense: EPA/dropback allowed +0.308 (32/32) over the last 4.

## Prop-relevant notes
- C.Tate dominates (26.8% of last-4 targets, 38.2% of air yards); W.Robinson has no last-4 targets.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- W.Robinson: no recorded target in the last 4 games; status UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, vs IND (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/tennessee-titans.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../tennessee-titans.md` and its source list.
