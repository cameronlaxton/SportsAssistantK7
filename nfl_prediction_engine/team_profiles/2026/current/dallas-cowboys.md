# Dallas Cowboys — Current-Season Profile (2026)
_Data: data/dallas-cowboys.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (5-8). Last reviewed 2026-12-16._

Baseline: the October release profile `../dallas-cowboys.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 5-8; points per game 29.6 for, 29.8 against. Season EPA/play +0.124, 3/32 on offense and EPA/play allowed +0.135, 32/32 on defense; last 4: EPA/play +0.173, 3/32, EPA/play allowed +0.232, 32/32.
- 5-8 despite a top-3 offense: the defense is 32/32 in EPA/play allowed for the season and the last 4.

## Offensive identity
- Passing: EPA/dropback +0.168, 5/32 (last 4: EPA/dropback +0.273, 2/32); Sack rate allowed 3.8%, 2/32.
- Running: EPA/designed run +0.011, 7/32 (last 4: EPA/designed run +0.018, 5/32); Success rate 49.8%, 3/32; Explosive play rate 7.8%, 21/32.
- Style: Pass rate over expected (pp) +1.3, 8/32, Offensive plays per game 69.3, 2/32 (last 4: Pass rate over expected (pp) +0.7, 12/32). Style ranks are hypotheses: game script and quarterback changes move both.
- D.Prescott is at +0.244 EPA/dropback over the last 4 with a 3.8% sack rate (2/32 season); C.Lamb and G.Pickens each have 31.7% of last-4 targets.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.179, 30/32 (last 4: EPA/dropback allowed +0.303, 31/32); Sack rate (defense) 7.2%, 12/32.
- Run defense: EPA/designed run allowed +0.039, 32/32 (last 4: EPA/designed run allowed +0.107, 30/32); Success rate allowed 49.5%, 31/32; Explosive play rate allowed 9.7%, 25/32; Takeaways per game 0.77, T-29/32.
- Bottom-two in EPA/play, EPA/designed run and success rate allowed; the pass rush is up (12.6% sack rate, 1/32 last 4) without stopping anything. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- D.Prescott: 497 dropbacks in 13 games, +0.153 EPA/dropback; last 4: 144 dropbacks, +0.244.
- C.Lamb: target share 32.8% season (154 targets, 13 games), 31.7% last 4; air-yards share 39.5%.
- G.Pickens: target share 22.6% season (106 targets, 12 games), 31.7% last 4; air-yards share 34.3%.
- R.Flournoy: target share 13.0% season (61 targets, 12 games), 9.4% last 4; air-yards share 11.0%.
- J.Williams: target share 8.3% season (39 targets, 12 games), 7.2% last 4; air-yards share -1.7%.
- J.Williams: carry share 72.2% season (231 designed runs), 72.6% last 4.
- T.Goodson: carry share 12.5% season (40 designed runs), 0.0% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/play allowed +0.135, 32/32 (last 4: EPA/play allowed +0.232, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/designed run allowed +0.039, 32/32 (last 4: EPA/designed run allowed +0.107, 30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/dropback allowed +0.179, 30/32 (last 4: EPA/dropback allowed +0.303, 31/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- The whole defense: EPA/play allowed +0.232 over the last 4 (32/32).

## Prop-relevant notes
- Shootout script is the norm (29.6 points for and 29.8 against a game). J.Williams carries 72.6% of last-4 designed runs.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 16:25 ET, at LA (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/dallas-cowboys.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../dallas-cowboys.md` and its source list.
