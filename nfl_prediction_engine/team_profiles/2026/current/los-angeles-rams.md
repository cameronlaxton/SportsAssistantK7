# Los Angeles Rams — Current-Season Profile (2026)
_Data: data/los-angeles-rams.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (7-6). Last reviewed 2026-12-16._

Baseline: the October release profile `../los-angeles-rams.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 7-6; points per game 22.8 for, 18.8 against. Season EPA/play +0.055, 9/32 on offense and EPA/play allowed -0.047, 5/32 on defense; last 4: EPA/play +0.044, 12/32, EPA/play allowed -0.037, 10/32.
- 7-6; a strong run game and run defense, but the pass offense has slipped (EPA/dropback 17/32 last 4) without P.Nacua and D.Adams.

## Offensive identity
- Passing: EPA/dropback +0.057, 14/32 (last 4: EPA/dropback +0.015, 17/32); Sack rate allowed 4.8%, 6/32.
- Running: EPA/designed run +0.022, 5/32 (last 4: EPA/designed run +0.032, 4/32); Success rate 49.0%, 5/32; Explosive play rate 7.9%, 17/32.
- Style: Pass rate over expected (pp) -1.1, 19/32, Offensive plays per game 67.8, 5/32 (last 4: Pass rate over expected (pp) -10.6, 30/32). Style ranks are hypotheses: game script and quarterback changes move both.
- B.Corum leads the backfield (59.4% of last-4 carries); the offense turned run-heavy (PROE -10.6, 30/32 last 4), likely because the top two receivers are missing.

## Defensive identity
- Pass defense: EPA/dropback allowed -0.041, 7/32 (last 4: EPA/dropback allowed -0.037, 8/32); Sack rate (defense) 5.0%, 31/32.
- Run defense: EPA/designed run allowed -0.101, 4/32 (last 4: EPA/designed run allowed -0.061, 10/32); Success rate allowed 42.7%, 9/32; Explosive play rate allowed 7.0%, 6/32; Takeaways per game 1.31, T-9/32.
- Top-5 run defense for the season (EPA/designed run allowed 4/32) with little pass rush (sack rate 31/32). Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- M.Stafford: 472 dropbacks in 13 games, +0.049 EPA/dropback; last 4: 115 dropbacks, -0.002.
- P.Nacua: target share 21.2% season (93 targets, 7 games), 0.0% last 4; air-yards share 22.1%.
- K.Williams: target share 13.2% season (58 targets, 12 games), 11.8% last 4; air-yards share 3.0%.
- T.Higbee: target share 13.2% season (58 targets, 12 games), 18.6% last 4; air-yards share 13.8%.
- D.Adams: target share 11.2% season (49 targets, 6 games), 0.0% last 4; air-yards share 22.6%.
- B.Corum: carry share 45.7% season (165 designed runs), 59.4% last 4.
- K.Williams: carry share 44.6% season (161 designed runs), 25.6% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Sack rate (defense) 5.0%, 31/32 (last 4: Sack rate (defense) 5.3%, 23/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Sack rate allowed 4.8%, 6/32 (last 4: Sack rate allowed 8.5%, 24/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass rush: sack rate 5.0% (31/32) for the season.

## Prop-relevant notes
- Without Nacua and Adams, K.Mumpfield (19.6%) and T.Higbee (18.6%) lead last-4 targets. Corum's carry share is rising.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- P.Nacua and D.Adams have no recorded target in the last 4 games; status UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 16:25 ET, vs DAL (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/los-angeles-rams.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../los-angeles-rams.md` and its source list.
