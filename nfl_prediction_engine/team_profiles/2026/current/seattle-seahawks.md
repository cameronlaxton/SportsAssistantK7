# Seattle Seahawks — Current-Season Profile (2026)
_Data: data/seattle-seahawks.md generated 2026-12-29T14:37:08.953672+00:00, stats window 2026 regular season Weeks 1–16, 15 games (10-5). Last-4 window: Weeks 13–16, 4 games (4-0). Last reviewed 2026-12-29._

Baseline: the October release profile `../seattle-seahawks.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–16, 15 games (10-5). Last-4 window: Weeks 13–16, 4 games (4-0). Offense EPA/play +0.031 (12/32), defense EPA/play allowed -0.060 (4/32); last 4: +0.184 (2/32) and -0.046 (9/32).
- Season: straight up 10-5, against the spread 7-6-2, over/under 6-9 (15 games). Last 4: ATS 3-1, O/U 2-2. Past cover counts describe the past; they are not probabilities.
- 10-5 and 4-0 over the last 4 after beating the Rams 20-13. Second in offense EPA/play over that span (+0.184 (2/32)) without a turnover. A win or tie in Week 17 clinches a playoff berth. (Playoff scenarios: Sports Illustrated, 2026-12-29.)

## Offensive identity
- Passing: EPA/dropback +0.129 (7/32), last 4 +0.370 (1/32); sack rate 7.5% (T-25/32).
- Running: EPA/designed run -0.079 (23/32), last 4 +0.052 (2/32); success rate, all plays 45.7% (10/32); explosive play rate, all plays 7.9% (T-21/32).
- Style: PROE -6.3 (29/32), last 4 -10.5 (30/32); plays per game 62.4 (T-24/32). Style ranks are hypotheses: game script and quarterback changes move both.
- S.Darnold's passing game is first over the last 4 (+0.370 (1/32)), and the run game is +0.052 (2/32). E.Wilson had 24 carries for 113 yards in Week 16 with Z.Charbonnet out. Run-leaning (PROE -10.5 (30/32)), partly from leading.

## Defensive identity
- Pass defense: EPA/dropback allowed -0.029 (5/32), last 4 +0.021 (13/32); sack rate 7.1% (T-9/32).
- Run defense: EPA/designed run allowed -0.110 (3/32), last 4 -0.163 (4/32). All plays: success rate allowed 40.8% (4/32); explosive play rate allowed 5.5% (1/32); takeaways per game 1.33 (T-11/32).
- Top-five for the season (-0.060 (4/32)) and first in explosives allowed (5.5% (1/32)). Success rate allowed has slipped to 46.9% (23/32) over the last 4. Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 73.6%, any blitzer 24.2% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): S.Darnold 383, +0.078, last 4 96; D.Lock 110, +0.311, last 4 0.
- J.Smith-Njigba: target share 36.9% season (148 targets), 37.3% last 4; air-yard share 54.6%.
- A.Barner: target share 14.2% season (57 targets), 12.0% last 4; air-yard share 6.6%.
- C.Kupp: target share 13.0% season (52 targets), 14.5% last 4; air-yard share 15.1%.
- E.Wilson: carry share 39.5% season (168 carries), 43.5% last 4; EPA/carry -0.046.
- Z.Charbonnet: carry share 26.6% season (113 carries), 42.7% last 4; EPA/carry -0.020.
- J.Price: carry share 15.1% season (64 carries), 0.0% last 4; EPA/carry -0.202.
- A last-4 share of 0.0% means no target or carry in those games: check availability rather than reading it as a role.

## Exploitable weaknesses
- No quality metric without a triggered falsifier ranks 24/32 or worse for the season or the last 4.
- Falsifier met over Weeks 15–16, so no longer listed: Offense sack rate 5.3% (13/32), last 4 6.2% (T-17/32). Two games is a small sample.

## Prop-relevant notes
- J.Smith-Njigba has 37.3% of last-4 targets and 54.6% of season air yards. If Charbonnet returns, expect Wilson's Week 16 volume to shrink; the last-4 split is 43.5% to 42.7%. Extra rest before Week 17.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Z.Charbonnet (concussion) missed Week 16; coach Mike Macdonald said December 28 he is optimistic about a Week 17 return. (Forbes via Yahoo Sports, 2026-12-28)
- J.Price (ACL) and D.Lock (elbow) are out for the season. (Yahoo Sports, 2026-12-28)
- Week 16 official game statuses (final, from the NFL injury report): Zach Charbonnet (RB, concussion) out; Irvin Charles (WR, ribs) questionable; Josh Jobe (CB, knee) out; Julian Neal (CB, hamstring) out.
- The Week 17 report was not posted when read on 2026-12-29: NFL.com's Week 17 page still showed the Week 16 report. Week 17 availability is UNVERIFIED unless a dated source above says otherwise.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-29: Drew Lock (QB), Jake Bobo (WR), George Holani (RB), Robbie Ouzts (RB), Elijah Arroyo (TE), Jadarian Price (RB).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 17: at CAR, Sunday 2027-01-03 13:00 ET; Bank of America Stadium (outdoors). Schedule line: favored by 3, total 45.5. Rest 9 days vs. 7 days. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/seattle-seahawks.md` (nfl_team_data.py, generated 2026-12-29T14:37:08.953672+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results. Single-game Week 16 figures and the Weeks 15–16 falsifier ranks were computed from the same captures with nfl_team_data.py's play filter.
- Yahoo Sports, NFL injury report, Week 17, 2026-12-28: https://sports.yahoo.com/fantasy/article/nfl-injury-report-week-17-latest-news-updates-for-ceedee-lamb-bijan-robinson-geno-smith-and-more-players-for-fantasy-football-championship-week-190543389.html
- Forbes via Yahoo Sports, Fantasy Football Week 17 Injury Report, 2026-12-28: https://sports.yahoo.com/fantasy/articles/fantasy-football-week-17-injury-034850726.html
- Sports Illustrated, NFL Week 17 clinching scenarios, 2026-12-29: https://www.si.com/nfl/nfl-week-17-playoff-clinching-scenarios-2026
- NFL official injury report, Week 16, read 2026-12-29: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-29: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../seattle-seahawks.md` and its source list.
