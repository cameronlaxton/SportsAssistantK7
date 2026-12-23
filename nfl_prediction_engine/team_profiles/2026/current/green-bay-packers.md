# Green Bay Packers — Current-Season Profile (2026)
_Data: data/green-bay-packers.md generated 2026-12-23T14:50:27.931159+00:00, stats window 2026 regular season Weeks 1–15, 14 games (8-6). Last-4 window: Weeks 12–15, 4 games (2-2). Last reviewed 2026-12-23._

Baseline: the October release profile `../green-bay-packers.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–15, 14 games (8-6). Last-4 window: Weeks 12–15, 4 games (2-2). Offense EPA/play +0.049 (10/32), defense EPA/play allowed +0.002 (13/32); last 4: +0.136 (5/32) and +0.055 (18/32).
- Season: straight up 8-6, against the spread 7-6-1, over/under 5-9 (14 games). Last 4: ATS 2-2, O/U 2-2. Past cover counts describe the past; they are not probabilities.
- 8-6 and 2-2 over the last 4. The passing game is strong (+0.212 (6/32) last 4) and the run game has turned around (+0.028 (8/32) last 4 vs -0.124 (28/32) season).

## Offensive identity
- Passing: EPA/dropback +0.146 (6/32), last 4 +0.212 (6/32); sack rate 5.3% (T-11/32).
- Running: EPA/designed run -0.124 (28/32), last 4 +0.028 (8/32); success rate 43.4% (18/32); explosive play rate 9.5% (T-5/32).
- Style: PROE +4.3 (T-3/32), last 4 +3.8 (5/32); plays per game 62.5 (T-23/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Love started every game. J.Jacobs is back in the lead role (60.8% of last-4 carries). C.Watson (26.4%) has passed M.Golden (20.0%) in last-4 targets.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.036 (13/32), last 4 +0.162 (24/32); sack rate 6.9% (11/32).
- Run defense: EPA/designed run allowed -0.047 (16/32), last 4 -0.048 (16/32); success rate allowed 46.1% (23/32); explosive play rate allowed 7.4% (8/32); takeaways per game 1.79 (T-1/32).
- Takeaways carry the unit (1.79 (T-1/32) a game season) but it has been leaky against the pass over the last 4 (+0.162 (24/32)). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 59.6%, any blitzer 37.7% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): J.Love 558, +0.146, last 4 138.
- M.Golden: target share 26.1% season (126 targets), 20.0% last 4; air-yard share 39.0%.
- C.Watson: target share 23.2% season (112 targets), 26.4% last 4; air-yard share 33.5%.
- T.Kraft: target share 13.9% season (67 targets), 8.8% last 4; air-yard share 8.6%.
- S.Williams: target share 6.2% season (30 targets), 12.0% last 4; air-yard share 5.6%.
- J.Jacobs: carry share 30.9% season (95 carries), 60.8% last 4; EPA/carry -0.083.
- K.Johnson: carry share 21.8% season (67 carries), 15.5% last 4; EPA/carry -0.187.

## Exploitable weaknesses
- Offense EPA/designed run: -0.124 (28/32) season, +0.028 (8/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense EPA/dropback allowed: +0.036 (13/32) season, +0.162 (24/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).

## Prop-relevant notes
- T.Kraft's targets are open: S.Williams (12.0%) and C.Brooks (10.4%) are the risers. Watson and Golden own the air yards (33.5% and 39.0% for the season). Short week: Friday at Chicago.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- T.Kraft suffered a significant MCL tear in Week 14 and is likely done for the season. (Yahoo Sports / Rotoworld, 2026-12-22)
- Week 15 official game statuses (final, from the NFL injury report): Warren Brinson (DT, groin) out; Karl Brooks (DT, knee) out; Brandon Cisse (CB, ankle) out; Skyy Moore (WR, rib) questionable; Collin Oliver (LB, calf) out.
- Week 16 practice so far (NFL injury report, read 2026-12-23; game statuses not yet posted): Josh Jacobs (RB) limited; Skyy Moore (WR) full; Christian Watson (WR) limited. Other non-participants: Brandon Cisse (CB), Kamal Hadden (CB).
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-23: Josh Whyle (TE), Tucker Kraft (TE), Luke Musgrave (TE), Jayden Reed (WR), McCallan Castles (TE), Thomas Yassmin (TE).
- In the season table but no longer on this roster (nflverse roster file): P.Strong (now Pittsburgh's practice squad).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 16: at CHI, Friday 2026-12-25 13:00 ET; Soldier Field (outdoors). Schedule line: underdog by 3.5, total 47.5. Rest 5 days vs. 6 days; division game. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/green-bay-packers.md` (nfl_team_data.py, generated 2026-12-23T14:50:27.931159+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results.
- Yahoo Sports / Rotoworld, NFL Week 16 injury report, 2026-12-22: https://sports.yahoo.com/fantasy/articles/nfl-week-16-injury-report-222502637.html
- NFL official injury report, Week 15, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG15
- NFL official injury report, Week 16, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-23: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../green-bay-packers.md` and its source list.
