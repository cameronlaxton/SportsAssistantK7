# Buffalo Bills — Current-Season Profile (2026)
_Data: data/buffalo-bills.md generated 2026-12-29T14:37:08.953672+00:00, stats window 2026 regular season Weeks 1–16, 15 games (13-2). Last-4 window: Weeks 13–16, 4 games (3-1). Last reviewed 2026-12-29._

Baseline: the October release profile `../buffalo-bills.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–16, 15 games (13-2). Last-4 window: Weeks 13–16, 4 games (3-1). Offense EPA/play +0.128 (2/32), defense EPA/play allowed +0.035 (22/32); last 4: +0.190 (1/32) and +0.155 (31/32).
- Season: straight up 13-2, against the spread 11-3-1, over/under 8-7 (15 games). Last 4: ATS 3-1, O/U 3-1. Past cover counts describe the past; they are not probabilities.
- 13-2 after winning 24-20 at Denver. The offense is first in EPA/play over the last 4 (+0.190 (1/32)); the defense is near the bottom (+0.155 (31/32)).

## Offensive identity
- Passing: EPA/dropback +0.200 (2/32), last 4 +0.330 (2/32); sack rate 5.3% (T-9/32).
- Running: EPA/designed run +0.031 (T-2/32), last 4 -0.072 (20/32); success rate, all plays 48.5% (6/32); explosive play rate, all plays 10.4% (3/32).
- Style: PROE -0.2 (15/32), last 4 +3.5 (4/32); plays per game 65.5 (T-8/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Allen has every dropback and the passing game is +0.330 (2/32) over the last 4. J.Cook holds 75.6% of last-4 carries, though the run game has cooled (-0.072 (20/32), against +0.031 (T-2/32) for the season).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.059 (18/32), last 4 +0.211 (29/32); sack rate 5.4% (24/32).
- Run defense: EPA/designed run allowed -0.012 (28/32), last 4 +0.049 (30/32). All plays: success rate allowed 46.4% (25/32); explosive play rate allowed 9.0% (T-19/32); takeaways per game 1.07 (T-19/32).
- Leaky everywhere over the last 4: +0.211 (29/32) against the pass, +0.049 (30/32) against the run, explosives at 11.4% (T-29/32). Opponents have thrown more than expected (PROE allowed +4.9 (1/32)), possibly from trailing. Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 64.1%, any blitzer 33.0% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): J.Allen 562, +0.195, last 4 163.
- K.Shakir: target share 20.9% season (91 targets), 24.2% last 4; air-yard share 13.8%.
- D.Moore: target share 18.2% season (79 targets), 19.5% last 4; air-yard share 27.5%.
- D.Kincaid: target share 15.4% season (67 targets), 18.8% last 4; air-yard share 14.7%.
- K.Coleman: target share 12.6% season (55 targets), 10.9% last 4; air-yard share 22.2%.
- J.Cook: carry share 75.0% season (306 carries), 75.6% last 4; EPA/carry +0.077.

## Exploitable weaknesses
- Defense EPA/designed run allowed: -0.012 (28/32) season, +0.049 (30/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense Success rate allowed: 46.4% (25/32) season, 49.6% (30/32) last 4. Falsifier: 16/32 or better over Weeks 16–17 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense Turnovers per game: 1.07 (T-19/32) season, 0.25 (T-30/32) last 4. Falsifier: 16/32 or better over Weeks 17–18 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Falsifier not met over Weeks 15–16: Defense turnovers per game 0.50 (T-22/32); Defense EPA/designed run allowed -0.005 (23/32).

## Prop-relevant notes
- K.Shakir (24.2%), D.Moore (19.5%) and D.Kincaid (18.8%) lead last-4 targets. Buffalo can lock up the AFC's top seed in Week 17, so late-game or Week 18 rest is a question to check.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- Buffalo clinches the AFC's No. 1 seed with a win or tie in Week 17. No plan to rest starters was found (UNVERIFIED). (Sports Illustrated, 2026-12-29)
- D.Moore (knee) returned to the Week 16 game; coach Joe Brady called the follow-up tests encouraging. Week 17 status UNVERIFIED. (Yardbarker, 2026-12-28)
- Week 16 official game statuses (final, from the NFL injury report): Zane Durant (DE, neck) out; Greg Gaines (DT, ankle) out; Landon Jackson (DE, concussion) out; Keleki Latu (TE, thumb) out; Greg Rousseau (LB, knee) questionable.
- The Week 17 report was not posted when read on 2026-12-29: NFL.com's Week 17 page still showed the Week 16 report. Week 17 availability is UNVERIFIED unless a dated source above says otherwise.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-29: Josh Palmer (WR).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 17: at MIA, Sunday 2027-01-03 13:00 ET; Hard Rock Stadium (outdoors). Schedule line: favored by 17.5, total 43.5. Rest 9 days vs. 7 days; division game. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/buffalo-bills.md` (nfl_team_data.py, generated 2026-12-29T14:37:08.953672+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results. Single-game Week 16 figures and the Weeks 15–16 falsifier ranks were computed from the same captures with nfl_team_data.py's play filter.
- Yardbarker, Joe Brady on D.J. Moore's knee, 2026-12-28: https://www.yardbarker.com/nfl/articles/joe_brady_shares_encouraging_test_results_for_dj_moores_knee/s1_17810_44770403
- Sports Illustrated, NFL Week 17 clinching scenarios, 2026-12-29: https://www.si.com/nfl/nfl-week-17-playoff-clinching-scenarios-2026
- NFL official injury report, Week 16, read 2026-12-29: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-29: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../buffalo-bills.md` and its source list.
