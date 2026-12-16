# Arizona Cardinals — Current-Season Profile (2026)
_Data: data/arizona-cardinals.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (4-9). Last reviewed 2026-12-16._

Baseline: the October release profile `../arizona-cardinals.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 4-9; points per game 19.0 for, 29.8 against. Season EPA/play -0.041, 26/32 on offense and EPA/play allowed +0.105, 30/32 on defense; last 4: EPA/play -0.152, 32/32, EPA/play allowed +0.146, 29/32.
- Trending down: the offense is 32/32 in EPA/play over the last 4 after J.Johnson replaced J.Brissett, and the last-4 pace (55.8 plays, T-30/32) fits a team trailing slowly or a run-first plan with a backup.

## Offensive identity
- Passing: EPA/dropback -0.070, 27/32 (last 4: EPA/dropback -0.251, 32/32); Sack rate allowed 7.1%, 21/32.
- Running: EPA/designed run -0.043, 16/32 (last 4: EPA/designed run -0.046, 21/32); Success rate 44.8%, 16/32; Explosive play rate 5.9%, 32/32.
- Style: Pass rate over expected (pp) -2.5, 23/32, Offensive plays per game 65.5, 11/32 (last 4: Pass rate over expected (pp) -11.1, 31/32). Style ranks are hypotheses: game script and quarterback changes move both.
- T.Allgeier has absorbed the backfield (62.6% of last-4 carries) with J.Love absent from the last 4 games; T.McBride is the passing game's floor at 31.7% of last-4 targets.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.216, 31/32 (last 4: EPA/dropback allowed +0.219, 29/32); Sack rate (defense) 5.7%, 22/32.
- Run defense: EPA/designed run allowed -0.049, 13/32 (last 4: EPA/designed run allowed +0.054, 28/32); Success rate allowed 46.1%, 21/32; Explosive play rate allowed 8.5%, 18/32; Takeaways per game 0.85, T-26/32.
- The pass defense is the problem (EPA/dropback allowed 31/32) and the run defense has slipped from 13/32 on the season to 28/32 over the last 4. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.Brissett: 322 dropbacks in 8 games, -0.062 EPA/dropback; last 4: 0 dropbacks.
- G.Minshew: 54 dropbacks in 2 games, +0.158 EPA/dropback; last 4: 0 dropbacks.
- J.Johnson: 51 dropbacks in 3 games, -0.275 EPA/dropback; last 4: 51 dropbacks, -0.275.
- T.McBride: target share 28.4% season (126 targets, 13 games), 31.7% last 4; air-yards share 24.7%.
- Mi.Wilson: target share 19.9% season (88 targets, 9 games), 0.0% last 4; air-yards share 28.7%.
- K.Bourne: target share 8.6% season (38 targets, 7 games), 0.0% last 4; air-yards share 6.5%.
- T.Allgeier: target share 6.5% season (29 targets, 12 games), 4.0% last 4; air-yards share -1.5%.
- T.Allgeier: carry share 48.2% season (151 designed runs), 62.6% last 4.
- J.Love: carry share 24.3% season (76 designed runs), 0.0% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- EPA/play -0.041, 26/32 (last 4: EPA/play -0.152, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/dropback -0.070, 27/32 (last 4: EPA/dropback -0.251, 32/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Explosive play rate 5.9%, 32/32 (last 4: Explosive play rate 7.6%, 22/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Pass protection with the backup: sack rate allowed 10.9% (29/32) and 2.50 giveaways a game (32/32) over the last 4.

## Prop-relevant notes
- Target concentration is extreme: McBride 31.7% of last-4 targets with Mi.Wilson and K.Bourne absent; H.Wallace (23.8% last 4) is the new No. 2. Allgeier's role is volume, not efficiency (EPA/designed run 21/32 last 4).
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Mi.Wilson, K.Bourne and J.Love have no recorded target or carry in the last 4 games; their status is UNVERIFIED here.
- Quarterback: J.Johnson took every dropback in the last 4 games; J.Brissett is on Baltimore's play-by-play since then, so the starter is UNVERIFIED until the report.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 16:05 ET, vs NYJ (nflverse schedule).

## Sources
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/arizona-cardinals.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../arizona-cardinals.md` and its source list.
