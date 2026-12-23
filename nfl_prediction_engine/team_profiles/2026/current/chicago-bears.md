# Chicago Bears — Current-Season Profile (2026)
_Data: data/chicago-bears.md generated 2026-12-23T14:50:27.931159+00:00, stats window 2026 regular season Weeks 1–15, 14 games (11-3). Last-4 window: Weeks 12–15, 4 games (3-1). Last reviewed 2026-12-23._

Baseline: the October release profile `../chicago-bears.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–15, 14 games (11-3). Last-4 window: Weeks 12–15, 4 games (3-1). Offense EPA/play +0.056 (9/32), defense EPA/play allowed -0.020 (9/32); last 4: +0.121 (6/32) and +0.032 (17/32).
- Season: straight up 11-3, against the spread 8-6, over/under 8-6 (14 games). Last 4: ATS 2-2, O/U 3-1. Past cover counts describe the past; they are not probabilities.
- 11-3; lost 28-34 at Buffalo after winning the previous four. The offense is up over the last 4 (EPA/play +0.121 (6/32)) as the defense eased off (+0.032 (17/32)).

## Offensive identity
- Passing: EPA/dropback +0.109 (11/32), last 4 +0.155 (8/32); sack rate 5.8% (14/32).
- Running: EPA/designed run -0.018 (11/32), last 4 +0.062 (3/32); success rate 46.1% (9/32); explosive play rate 9.1% (T-7/32).
- Style: PROE +0.6 (11/32), last 4 +1.7 (8/32); plays per game 69.4 (1/32). Style ranks are hypotheses: game script and quarterback changes move both.
- C.Williams started all four; the backfield belongs to K.Monangai (53.8% of last-4 carries vs 32.3% for D.Swift) and the run game improved with it (+0.062 (3/32)). Most plays per game in the league (69.4 (1/32)).

## Defensive identity
- Pass defense: EPA/dropback allowed -0.021 (6/32), last 4 +0.013 (T-11/32); sack rate 7.4% (5/32).
- Run defense: EPA/designed run allowed -0.019 (T-24/32), last 4 +0.062 (27/32); success rate allowed 42.0% (7/32); explosive play rate allowed 9.1% (T-22/32); takeaways per game 1.21 (T-13/32).
- The pass defense is still top-six for the season (-0.021 (6/32)) but only +0.013 (T-11/32) over the last 4; the run defense is the soft side (-0.019 (T-24/32) season, +0.062 (27/32) last 4). Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 65.5%, any blitzer 32.0% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): C.Williams 436, +0.144, last 4 169; T.Bagent 75, +0.005, last 4 0; C.Keenum 60, -0.017, last 4 0.
- L.Burden: target share 21.5% season (95 targets), 20.3% last 4; air-yard share 18.5%.
- R.Odunze: target share 18.8% season (83 targets), 21.9% last 4; air-yard share 36.5%.
- K.Raymond: target share 15.2% season (67 targets), 17.2% last 4; air-yard share 15.2%.
- C.Loveland: target share 13.8% season (61 targets), 0.8% last 4; air-yard share 11.1%.
- D.Swift: carry share 50.5% season (198 carries), 32.3% last 4; EPA/carry -0.041.
- K.Monangai: carry share 30.1% season (118 carries), 53.8% last 4; EPA/carry +0.057.

## Exploitable weaknesses
- Offense Turnovers per game: 1.50 (T-24/32) season, 0.50 (T-4/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense EPA/designed run allowed: -0.019 (T-24/32) season, +0.062 (27/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense Explosive play rate allowed: 9.1% (T-22/32) season, 10.3% (25/32) last 4. Falsifier: 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).

## Prop-relevant notes
- R.Odunze (21.9%) and L.Burden (20.3%) lead last-4 targets, with S.Roush (8.6%) covering tight end. A C.Loveland return would pull targets from Roush and the slot. Short week: Friday against Green Bay.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- C.Loveland (MCL sprain) returned to practice December 22 for the first time since Thanksgiving; Week 16 status not settled. (Yahoo Sports, 2026-12-22)
- Week 15 official game statuses (final, from the NFL injury report): Hayden Large (TE, abdomen) questionable; Cam Lewis (S, ankle) out; Colston Loveland (TE, knee) out; Clark Phillips III (CB, knee) out; Ozzy Trapilo (T, foot) out.
- Week 16 practice so far (NFL injury report, read 2026-12-23; game statuses not yet posted): Colston Loveland (TE) limited; Zavier Scott (RB) full. Other non-participants: Kyler Gordon (CB), Elijah Hicks (S), Buddy Johnson (LB), Clark Phillips III (CB), Dillon Thieneman (S).
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-23: Ray-Ray McCloud (WR), Stephen Carlson (TE), Cole Kmet (TE), Nikola Kalinic (TE), Brittain Brown (RB), Zavier Scott (RB).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 16: vs. GB, Friday 2026-12-25 13:00 ET; Soldier Field (outdoors). Schedule line: favored by 3.5, total 47.5. Rest 6 days vs. 5 days; division game. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/chicago-bears.md` (nfl_team_data.py, generated 2026-12-23T14:50:27.931159+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results.
- Yahoo Sports, NFL news live updates, 2026-12-22: https://sports.yahoo.com/nfl/live/nfl-news-injury-updates-week-16-131528276.html
- NFL official injury report, Week 15, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG15
- NFL official injury report, Week 16, read 2026-12-23: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-23: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../chicago-bears.md` and its source list.
