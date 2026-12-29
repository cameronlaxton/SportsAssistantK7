# Green Bay Packers — Current-Season Profile (2026)
_Data: data/green-bay-packers.md generated 2026-12-29T14:37:08.953672+00:00, stats window 2026 regular season Weeks 1–16, 15 games (8-7). Last-4 window: Weeks 13–16, 4 games (2-2). Last reviewed 2026-12-29._

Baseline: the October release profile `../green-bay-packers.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–16, 15 games (8-7). Last-4 window: Weeks 13–16, 4 games (2-2). Offense EPA/play +0.050 (11/32), defense EPA/play allowed +0.002 (13/32); last 4: +0.168 (3/32) and +0.046 (22/32).
- Season: straight up 8-7, against the spread 8-6-1, over/under 5-10 (15 games). Last 4: ATS 3-1, O/U 2-2. Past cover counts describe the past; they are not probabilities.
- 8-7 after a 19-21 loss at Chicago; a loss or tie in Week 17 eliminates Green Bay. The offense is +0.168 (3/32) over the last 4. (Playoff scenarios: Sports Illustrated, 2026-12-29.)

## Offensive identity
- Passing: EPA/dropback +0.148 (6/32), last 4 +0.284 (3/32); sack rate 5.3% (T-9/32).
- Running: EPA/designed run -0.128 (30/32), last 4 -0.000 (10/32); success rate, all plays 43.4% (20/32); explosive play rate, all plays 9.4% (4/32).
- Style: PROE +3.8 (4/32), last 4 +1.7 (T-8/32); plays per game 62.4 (T-24/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Love's passing game is +0.284 (3/32) over the last 4. J.Jacobs has 74.3% of last-4 carries, but had 29 yards on 16 in Week 16 and the season run game is -0.128 (30/32).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.029 (13/32), last 4 +0.127 (22/32); sack rate 7.1% (T-9/32).
- Run defense: EPA/designed run allowed -0.037 (19/32), last 4 -0.045 (18/32). All plays: success rate allowed 46.0% (23/32); explosive play rate allowed 7.1% (T-7/32); takeaways per game 1.73 (T-1/32).
- Tied for the season lead in takeaways (1.73 (T-1/32) a game). The pass defense is +0.127 (22/32) over the last 4, a window that includes Buffalo's 40 points in Week 14. Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 58.1%, any blitzer 39.1% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): J.Love 600, +0.149, last 4 147.
- M.Golden: target share 25.5% season (132 targets), 19.8% last 4; air-yard share 36.9%.
- C.Watson: target share 23.2% season (120 targets), 28.2% last 4; air-yard share 34.4%.
- T.Kraft: target share 12.9% season (67 targets), 4.6% last 4; air-yard share 7.9%.
- S.Williams: target share 7.3% season (38 targets), 15.3% last 4; air-yard share 7.0%.
- J.Jacobs: carry share 34.3% season (111 carries), 74.3% last 4; EPA/carry -0.114.
- K.Johnson: carry share 20.7% season (67 carries), 6.9% last 4; EPA/carry -0.187.
- M.Lloyd: carry share 19.1% season (62 carries), 0.0% last 4; EPA/carry -0.197.
- A last-4 share of 0.0% means no target or carry in those games: check availability rather than reading it as a role.

## Exploitable weaknesses
- Offense EPA/designed run: -0.128 (30/32) season, -0.000 (10/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Falsifier met over Weeks 15–16, so no longer listed: Defense EPA/dropback allowed -0.084 (T-10/32), last 4 +0.127 (22/32). Two games is a small sample.
- Falsifier not met over Weeks 15–16: Offense EPA/designed run -0.037 (17/32).

## Prop-relevant notes
- C.Watson leads last-4 targets (28.2%), with M.Golden (19.8%) next. S.Williams is up to 15.3% after 6 catches on 8 targets for 105 yards in Week 16. Monday game, with extra rest.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- T.Kraft (knee) and J.Reed (neck) are out for the season. (Yahoo Sports, 2026-12-28)
- Week 16 official game statuses (final, from the NFL injury report): Warren Brinson (DT, groin) questionable; Brandon Cisse (CB, ankle) out; Kamal Hadden (CB, hamstring) out; Collin Oliver (LB, calf) out.
- The Week 17 report was not posted when read on 2026-12-29: NFL.com's Week 17 page still showed the Week 16 report. Week 17 availability is UNVERIFIED unless a dated source above says otherwise.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-29: Josh Whyle (TE), Tucker Kraft (TE), Luke Musgrave (TE), Jayden Reed (WR), McCallan Castles (TE), Thomas Yassmin (TE).
- In the season table but no longer on this roster (nflverse roster file): P.Strong (now Pittsburgh's practice squad).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 17: vs. HOU, Monday 2027-01-04 20:15 ET; Lambeau Field (outdoors). Schedule line: favored by 3.5, total 42.5. Rest 10 days vs. 11 days. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/green-bay-packers.md` (nfl_team_data.py, generated 2026-12-29T14:37:08.953672+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results. Single-game Week 16 figures and the Weeks 15–16 falsifier ranks were computed from the same captures with nfl_team_data.py's play filter.
- Yahoo Sports, NFL injury report, Week 17, 2026-12-28: https://sports.yahoo.com/fantasy/article/nfl-injury-report-week-17-latest-news-updates-for-ceedee-lamb-bijan-robinson-geno-smith-and-more-players-for-fantasy-football-championship-week-190543389.html
- Sports Illustrated, NFL Week 17 clinching scenarios, 2026-12-29: https://www.si.com/nfl/nfl-week-17-playoff-clinching-scenarios-2026
- NFL official injury report, Week 16, read 2026-12-29: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-29: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../green-bay-packers.md` and its source list.
