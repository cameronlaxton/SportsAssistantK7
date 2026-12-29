# Chicago Bears — Current-Season Profile (2026)
_Data: data/chicago-bears.md generated 2026-12-29T14:37:08.953672+00:00, stats window 2026 regular season Weeks 1–16, 15 games (12-3). Last-4 window: Weeks 13–16, 4 games (3-1). Last reviewed 2026-12-29._

Baseline: the October release profile `../chicago-bears.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–16, 15 games (12-3). Last-4 window: Weeks 13–16, 4 games (3-1). Offense EPA/play +0.052 (9/32), defense EPA/play allowed -0.015 (T-9/32); last 4: +0.070 (8/32) and +0.004 (T-14/32).
- Season: straight up 12-3, against the spread 8-7, over/under 8-7 (15 games). Last 4: ATS 1-3, O/U 2-2. Past cover counts describe the past; they are not probabilities.
- 12-3 after beating Green Bay 21-19. Week 17 against Detroit decides the NFC North. (Playoff scenarios: Sports Illustrated, 2026-12-29.)

## Offensive identity
- Passing: EPA/dropback +0.098 (13/32), last 4 +0.119 (T-9/32); sack rate 6.0% (T-14/32).
- Running: EPA/designed run -0.011 (11/32), last 4 +0.002 (9/32); success rate, all plays 46.0% (9/32); explosive play rate, all plays 8.7% (10/32).
- Style: PROE +0.1 (12/32), last 4 -1.2 (14/32); plays per game 69.3 (1/32). Style ranks are hypotheses: game script and quarterback changes move both.
- C.Williams has started every game of the last 4. K.Monangai led last-4 carries (52.4%) before his Week 16 knee injury, so the backfield returns to D.Swift (38.1% last 4, 50.9% season).

## Defensive identity
- Pass defense: EPA/dropback allowed -0.007 (7/32), last 4 +0.045 (16/32); sack rate 7.2% (T-7/32).
- Run defense: EPA/designed run allowed -0.029 (23/32), last 4 -0.068 (13/32). All plays: success rate allowed 42.0% (T-7/32); explosive play rate allowed 9.0% (T-19/32); takeaways per game 1.27 (T-13/32).
- Top-ten by EPA/play for the season (-0.015 (T-9/32)) and +0.004 (T-14/32) over the last 4. The run defense has recovered (-0.068 (13/32)), but the pass rush has faded (5.4% (22/32)). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 66.9%, any blitzer 30.9% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): C.Williams 469, +0.128, last 4 150; T.Bagent 75, +0.005, last 4 0; C.Keenum 60, -0.017, last 4 0.
- L.Burden: target share 21.3% season (99 targets), 21.7% last 4; air-yard share 18.8%.
- R.Odunze: target share 18.3% season (85 targets), 19.8% last 4; air-yard share 35.7%.
- K.Raymond: target share 15.1% season (70 targets), 18.9% last 4; air-yard share 14.9%.
- C.Loveland: target share 14.2% season (66 targets), 4.7% last 4; air-yard share 11.6%.
- D.Swift: carry share 50.9% season (217 carries), 38.1% last 4; EPA/carry -0.035.
- K.Monangai: carry share 30.8% season (131 carries), 52.4% last 4; EPA/carry +0.078.

## Exploitable weaknesses
- No quality metric without a triggered falsifier ranks 24/32 or worse for the season or the last 4.
- Falsifier met over Weeks 15–16, so no longer listed: Offense turnovers per game 0.50 (T-3/32), last 4 0.50 (T-2/32); Defense EPA/designed run allowed -0.086 (12/32), last 4 -0.068 (13/32). Two games is a small sample.

## Prop-relevant notes
- Swift's last-4 share understates his role without Monangai. C.Loveland returned in Week 16 and led the team with five targets, so his 4.7% last-4 share is low; L.Burden (21.7%) and R.Odunze (19.8%) lead the window.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- K.Monangai suffered an MCL sprain on December 25 and is not expected to play in Week 17; D.Swift leads, with R.Johnson and S.Ahmed behind him. (Forbes via Yahoo Sports, 2026-12-28)
- Week 16 official game statuses (final, from the NFL injury report): Coby Bryant (S, knee) questionable; Kyler Gordon (CB, hamstring) out; Elijah Hicks (S, toe) out; Buddy Johnson (LB, hamstring) out; Clark Phillips III (CB, knee) out; Zavier Scott (RB, thumb) questionable; Dillon Thieneman (S, concussion) questionable.
- The Week 17 report was not posted when read on 2026-12-29: NFL.com's Week 17 page still showed the Week 16 report. Week 17 availability is UNVERIFIED unless a dated source above says otherwise.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-29: Ray-Ray McCloud (WR), Stephen Carlson (TE), Cole Kmet (TE), Nikola Kalinic (TE), Brittain Brown (RB), Zavier Scott (RB).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 17: vs. DET, Sunday 2027-01-03 16:25 ET; Soldier Field (outdoors). Schedule line: favored by 4.5, total 50.5. Rest 9 days vs. 6 days; division game. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/chicago-bears.md` (nfl_team_data.py, generated 2026-12-29T14:37:08.953672+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results. Single-game Week 16 figures and the Weeks 15–16 falsifier ranks were computed from the same captures with nfl_team_data.py's play filter.
- Forbes via Yahoo Sports, Fantasy Football Week 17 Injury Report, 2026-12-28: https://sports.yahoo.com/fantasy/articles/fantasy-football-week-17-injury-034850726.html
- Sports Illustrated, NFL Week 17 clinching scenarios, 2026-12-29: https://www.si.com/nfl/nfl-week-17-playoff-clinching-scenarios-2026
- NFL official injury report, Week 16, read 2026-12-29: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-29: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../chicago-bears.md` and its source list.
