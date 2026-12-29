# Minnesota Vikings — Current-Season Profile (2026)
_Data: data/minnesota-vikings.md generated 2026-12-29T14:37:08.953672+00:00, stats window 2026 regular season Weeks 1–16, 15 games (10-5). Last-4 window: Weeks 13–16, 4 games (2-2). Last reviewed 2026-12-29._

Baseline: the October release profile `../minnesota-vikings.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–16, 15 games (10-5). Last-4 window: Weeks 13–16, 4 games (2-2). Offense EPA/play -0.058 (25/32), defense EPA/play allowed -0.068 (3/32); last 4: -0.010 (21/32) and -0.022 (11/32).
- Season: straight up 10-5, against the spread 7-8, over/under 5-10 (15 games). Last 4: ATS 1-3, O/U 2-2. Past cover counts describe the past; they are not probabilities.
- 10-5 after a 10-17 home loss to Washington, its second straight. A win or tie in Week 17 clinches a playoff berth. The defense has eased to -0.022 (11/32) over the last 4. (Playoff scenarios: Sports Illustrated, 2026-12-29.)

## Offensive identity
- Passing: EPA/dropback -0.051 (25/32), last 4 -0.001 (21/32); sack rate 7.0% (23/32).
- Running: EPA/designed run -0.070 (21/32), last 4 -0.028 (15/32); success rate, all plays 43.6% (19/32); explosive play rate, all plays 8.3% (T-14/32).
- Style: PROE +2.1 (T-5/32), last 4 +3.1 (5/32); plays per game 62.6 (23/32). Style ranks are hypotheses: game script and quarterback changes move both.
- K.Cousins started all four. Success rate is fine (48.0% (T-6/32)), but turnovers (2.00 (T-29/32) a game) and sacks (7.3% (T-22/32)) hold EPA/dropback to -0.001 (21/32).

## Defensive identity
- Pass defense: EPA/dropback allowed -0.078 (1/32), last 4 -0.022 (9/32); sack rate 10.2% (1/32).
- Run defense: EPA/designed run allowed -0.055 (12/32), last 4 -0.023 (21/32). All plays: success rate allowed 40.5% (2/32); explosive play rate allowed 8.2% (T-13/32); takeaways per game 1.40 (10/32).
- First against the pass (-0.078 (1/32)) and in sack rate (10.2% (1/32)) for the season; -0.022 (9/32) against the pass over the last 4, with takeaways down to 0.50 (T-26/32) a game. Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 30.8%, any blitzer 67.5% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): K.Cousins 291, -0.005, last 4 178; K.Murray 198, -0.056, last 4 0; C.Wentz 84, -0.181, last 4 0.
- J.Jefferson: target share 29.8% season (139 targets), 34.4% last 4; air-yard share 37.2%.
- T.Hockenson: target share 18.5% season (86 targets), 18.8% last 4; air-yard share 16.5%.
- J.Addison: target share 13.3% season (62 targets), 16.9% last 4; air-yard share 21.6%.
- A.Jones: carry share 53.2% season (185 carries), 43.8% last 4; EPA/carry -0.062.
- J.Mason: carry share 36.5% season (127 carries), 45.8% last 4; EPA/carry -0.079.

## Exploitable weaknesses
- Offense Turnovers per game: 1.33 (T-21/32) season, 2.00 (T-29/32) last 4. Falsifier: 16/32 or better over Weeks 16–17 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Offense EPA/play: -0.058 (25/32) season, -0.010 (21/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Offense EPA/dropback: -0.051 (25/32) season, -0.001 (21/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Falsifier not met over Weeks 15–16: Offense EPA/play -0.066 (22/32); Offense EPA/dropback -0.112 (25/32).

## Prop-relevant notes
- J.Jefferson (34.4%) leads T.Hockenson (18.8%) and J.Addison (16.9%). J.Mason (45.8%) and A.Jones (43.8%) split carries. Pass-heavy lately (PROE +3.1 (5/32)), partly from trailing.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- No Vikings skill player other than TE Josh Oliver (biceps, out) carried a Week 16 game designation. (NFL official injury report, Week 16, read 2026-12-29)
- Week 16 official game statuses (final, from the NFL injury report): Josh Oliver (TE, biceps) out; James Pierre (CB, concussion) questionable; Kyle Van Noy (LB, hamstring) out.
- The Week 17 report was not posted when read on 2026-12-29: NFL.com's Week 17 page still showed the Week 16 report. Week 17 availability is UNVERIFIED unless a dated source above says otherwise.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-29: Josh Oliver (TE), Gavin Bartholomew (TE), Demond Claiborne (RB).
- In the season table but no longer on this roster (nflverse roster file): J.Jennings (released).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 17: at NYJ, Sunday 2027-01-03 13:00 ET; MetLife Stadium (outdoors). Schedule line: favored by 4.5, total 37.5. Rest 8 days vs. 7 days. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/minnesota-vikings.md` (nfl_team_data.py, generated 2026-12-29T14:37:08.953672+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results. Single-game Week 16 figures and the Weeks 15–16 falsifier ranks were computed from the same captures with nfl_team_data.py's play filter.
- Sports Illustrated, NFL Week 17 clinching scenarios, 2026-12-29: https://www.si.com/nfl/nfl-week-17-playoff-clinching-scenarios-2026
- NFL official injury report, Week 16, read 2026-12-29: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-29: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../minnesota-vikings.md` and its source list.
