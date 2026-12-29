# Dallas Cowboys — Current-Season Profile (2026)
_Data: data/dallas-cowboys.md generated 2026-12-29T14:37:08.953672+00:00, stats window 2026 regular season Weeks 1–16, 15 games (5-10). Last-4 window: Weeks 12–16, 4 games (0-4). Last reviewed 2026-12-29._

Baseline: the October release profile `../dallas-cowboys.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–16, 15 games (5-10). Last-4 window: Weeks 12–16, 4 games (0-4). Offense EPA/play +0.121 (3/32), defense EPA/play allowed +0.140 (32/32); last 4: +0.048 (11/32) and +0.184 (32/32).
- Season: straight up 5-10, against the spread 4-10-1, over/under 10-5 (15 games). Last 4: ATS 0-4, O/U 2-2. Past cover counts describe the past; they are not probabilities.
- 5-10, eliminated, and 0-4 over the last 4 after a 24-30 loss to Jacksonville. The season offense is top-three (+0.121 (3/32)); the defense is last (+0.140 (32/32)). (Elimination: Forbes via Yahoo Sports, 2026-12-28.)

## Offensive identity
- Passing: EPA/dropback +0.185 (5/32), last 4 +0.113 (T-12/32); sack rate 3.9% (3/32).
- Running: EPA/designed run +0.008 (7/32), last 4 -0.054 (18/32); success rate, all plays 50.0% (T-3/32); explosive play rate, all plays 7.9% (T-21/32).
- Style: PROE +1.6 (8/32), last 4 -0.3 (12/32); plays per game 67.8 (3/32). Style ranks are hypotheses: game script and quarterback changes move both.
- G.Pickens now leads last-4 targets (33.3%) ahead of C.Lamb (25.8%). D.Prescott's passing game is still +0.113 (T-12/32) over the last 4, with more turnovers (1.75 (T-27/32) a game).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.199 (31/32), last 4 +0.249 (30/32); sack rate 6.3% (14/32).
- Run defense: EPA/designed run allowed +0.062 (32/32), last 4 +0.122 (32/32). All plays: success rate allowed 50.6% (32/32); explosive play rate allowed 9.9% (T-29/32); takeaways per game 0.73 (T-29/32).
- Last in the league over the last 4 by EPA/play (+0.184 (32/32)), success rate (55.7% (32/32)) and EPA/designed run (+0.122 (32/32)). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 71.1%, any blitzer 24.9% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): D.Prescott 645, +0.184, last 4 154.
- C.Lamb: target share 30.9% season (164 targets), 25.8% last 4; air-yard share 38.2%.
- G.Pickens: target share 24.5% season (130 targets), 33.3% last 4; air-yard share 36.9%.
- R.Flournoy: target share 12.8% season (68 targets), 10.8% last 4; air-yard share 10.0%.
- J.Williams: carry share 71.8% season (257 carries), 70.4% last 4; EPA/carry +0.000.

## Exploitable weaknesses
- Defense EPA/play allowed: +0.140 (32/32) season, +0.184 (32/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense EPA/designed run allowed: +0.062 (32/32) season, +0.122 (32/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense Success rate allowed: 50.6% (32/32) season, 55.7% (32/32) last 4. Falsifier: 16/32 or better over Weeks 16–17 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Falsifier not met over Weeks 15–16: Defense EPA/play allowed +0.167 (32/32); Defense EPA/designed run allowed +0.184 (32/32).

## Prop-relevant notes
- If Lamb sits, Pickens (15 targets in Week 16) and R.Flournoy (10.8%) gain. J.Williams carries 70.4% of last-4 runs, and B.Spann-Ford has the tight end targets with J.Ferguson out.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- C.Lamb is in the concussion protocol after the Week 16 loss to Jacksonville; Week 17 status UNVERIFIED. (Yahoo Sports, 2026-12-28; Forbes via Yahoo Sports, 2026-12-28)
- J.Ferguson (knee) is out for the season. (Yahoo Sports, 2026-12-28; nflverse 2026 roster file, updated 2026-12-29)
- Week 16 official game statuses (final, from the NFL injury report): Camden Brown (WR, collarbone) out; Tyler Goodson (RB, knee) questionable; Otito Ogbonnia (DE, ankle) questionable.
- The Week 17 report was not posted when read on 2026-12-29: NFL.com's Week 17 page still showed the Week 16 report. Week 17 availability is UNVERIFIED unless a dated source above says otherwise.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-29: Malik Davis (RB), Jake Ferguson (TE), Princeton Fant (TE), Camden Brown (WR).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 17: vs. NYG, Sunday 2027-01-03 13:00 ET; AT&T Stadium (roof UNVERIFIED). Schedule line: favored by 3, total 53.5. Rest 7 days vs. 6 days; division game. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/dallas-cowboys.md` (nfl_team_data.py, generated 2026-12-29T14:37:08.953672+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results. Single-game Week 16 figures and the Weeks 15–16 falsifier ranks were computed from the same captures with nfl_team_data.py's play filter.
- Yahoo Sports, NFL injury report, Week 17, 2026-12-28: https://sports.yahoo.com/fantasy/article/nfl-injury-report-week-17-latest-news-updates-for-ceedee-lamb-bijan-robinson-geno-smith-and-more-players-for-fantasy-football-championship-week-190543389.html
- Forbes via Yahoo Sports, Fantasy Football Week 17 Injury Report, 2026-12-28: https://sports.yahoo.com/fantasy/articles/fantasy-football-week-17-injury-034850726.html
- NFL official injury report, Week 16, read 2026-12-29: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-29: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../dallas-cowboys.md` and its source list.
