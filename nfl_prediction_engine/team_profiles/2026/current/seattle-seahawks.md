# Seattle Seahawks — Current-Season Profile (2026)
_Data: data/seattle-seahawks.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (8-5). Last reviewed 2026-12-16._

Baseline: the October release profile `../seattle-seahawks.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 8-5; points per game 24.2 for, 16.5 against. Season EPA/play +0.021, 14/32 on offense and EPA/play allowed -0.068, 3/32 on defense; last 4: EPA/play +0.119, 5/32, EPA/play allowed -0.095, 3/32.
- 8-5 with a top-3 defense (EPA/play allowed 3/32, success rate allowed 1/32) and a surging pass offense (EPA/dropback 3/32 last 4).

## Offensive identity
- Passing: EPA/dropback +0.111, 10/32 (last 4: EPA/dropback +0.264, 3/32); Sack rate allowed 8.2%, 26/32.
- Running: EPA/designed run -0.097, 24/32 (last 4: EPA/designed run +0.014, 6/32); Success rate 45.1%, 13/32; Explosive play rate 7.8%, 20/32.
- Style: Pass rate over expected (pp) -6.3, 29/32, Offensive plays per game 63.0, 19/32 (last 4: Pass rate over expected (pp) -11.4, 32/32). Style ranks are hypotheses: game script and quarterback changes move both.
- S.Darnold at +0.283 EPA/dropback over the last 4; the line allows 15.5% sacks over the last 4 (32/32).

## Defensive identity
- Pass defense: EPA/dropback allowed -0.081, 3/32 (last 4: EPA/dropback allowed -0.111, 4/32); Sack rate (defense) 7.7%, 6/32.
- Run defense: EPA/designed run allowed -0.103, 3/32 (last 4: EPA/designed run allowed -0.146, 4/32); Success rate allowed 39.6%, 1/32; Explosive play rate allowed 5.4%, 1/32; Takeaways per game 1.31, T-9/32.
- Elite across the board and fewest explosives allowed (5.4%, 1/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- S.Darnold: 298 dropbacks in 10 games, +0.021 EPA/dropback; last 4: 70 dropbacks, +0.283.
- D.Lock: 98 dropbacks in 4 games, +0.303 EPA/dropback; last 4: 20 dropbacks, +0.379.
- J.Smith-Njigba: target share 36.6% season (129 targets, 13 games), 41.1% last 4; air-yards share 54.9%.
- A.Barner: target share 14.5% season (51 targets, 13 games), 17.8% last 4; air-yards share 6.3%.
- C.Kupp: target share 11.9% season (42 targets, 13 games), 11.0% last 4; air-yards share 13.2%.
- R.Shaheed: target share 11.1% season (39 targets, 11 games), 11.0% last 4; air-yards share 15.0%.
- E.Wilson: carry share 37.1% season (135 designed runs), 19.5% last 4.
- Z.Charbonnet: carry share 26.9% season (98 designed runs), 61.8% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Sack rate allowed 8.2%, 26/32 (last 4: Sack rate allowed 15.5%, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/designed run -0.097, 24/32 (last 4: EPA/designed run +0.014, 6/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass protection: sack rate allowed 15.5% (32/32) over the last 4.

## Prop-relevant notes
- J.Smith-Njigba is the most concentrated target in the league in this build (41.1% of last-4 targets, 54.9% of air yards). Z.Charbonnet has taken over the backfield (61.8% of last-4 carries).
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-19 17:00 ET, at PHI (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/seattle-seahawks.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../seattle-seahawks.md` and its source list.
