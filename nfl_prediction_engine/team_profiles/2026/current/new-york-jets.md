# New York Jets — Current-Season Profile (2026)
_Data: data/new-york-jets.md generated 2026-12-29T14:37:08.953672+00:00, stats window 2026 regular season Weeks 1–16, 15 games (6-9). Last-4 window: Weeks 12–16, 4 games (3-1). Last reviewed 2026-12-29._

Baseline: the October release profile `../new-york-jets.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- 2026 regular season Weeks 1–16, 15 games (6-9). Last-4 window: Weeks 12–16, 4 games (3-1). Offense EPA/play +0.026 (13/32), defense EPA/play allowed +0.030 (T-17/32); last 4: +0.058 (9/32) and -0.153 (1/32).
- Season: straight up 6-9, against the spread 9-5-1, over/under 7-8 (15 games). Last 4: ATS 4-0, O/U 2-2. Past cover counts describe the past; they are not probabilities.
- 6-9 but 3-1 over the last 4 after a 34-0 win over New England. The defense is first in EPA/play over that span (-0.153 (1/32)).

## Offensive identity
- Passing: EPA/dropback +0.102 (11/32), last 4 +0.240 (4/32); sack rate 7.4% (24/32).
- Running: EPA/designed run -0.072 (22/32), last 4 -0.115 (26/32); success rate, all plays 46.4% (8/32); explosive play rate, all plays 9.3% (T-5/32).
- Style: PROE -3.5 (24/32), last 4 -4.6 (22/32); plays per game 63.5 (17/32). Style ranks are hypotheses: game script and quarterback changes move both.
- C.Klubnik took over in the first quarter of Week 16 and is at +0.247 EPA/dropback on the season. The run game is high volume, low return (-0.115 (26/32)), split between B.Allen (53.3%) and B.Hall (40.9%).

## Defensive identity
- Pass defense: EPA/dropback allowed +0.086 (22/32), last 4 -0.121 (2/32); sack rate 7.6% (5/32).
- Run defense: EPA/designed run allowed -0.051 (14/32), last 4 -0.217 (2/32). All plays: success rate allowed 46.7% (28/32); explosive play rate allowed 8.2% (T-13/32); takeaways per game 1.07 (T-19/32).
- Second against both the pass (-0.121 (2/32)) and the run (-0.217 (2/32)) over the last 4. The opponents were Miami, Denver, Arizona and New England, so quality is part of it. Ranks are not opponent-adjusted. Coverage shells are UNVERIFIED: play-by-play does not chart them. FTN charting via nflverse: four-man rush 63.2%, any blitzer 33.2% of charted dropbacks.

## Usage and quarterback
- Quarterbacks (season dropbacks, EPA/dropback; last-4 dropbacks from the per-game results table): G.Smith 476, +0.083, last 4 100; C.Klubnik 61, +0.247, last 4 35.
- G.Wilson: target share 26.1% season (111 targets), 26.9% last 4; air-yard share 35.7%.
- A.Mitchell: target share 13.4% season (57 targets), 11.1% last 4; air-yard share 29.6%.
- K.Sadiq: target share 11.5% season (49 targets), 12.0% last 4; air-yard share 7.8%.
- M.Taylor: target share 10.6% season (45 targets), 13.0% last 4; air-yard share 10.5%.
- B.Hall: target share 8.2% season (35 targets), 13.0% last 4; air-yard share 0.2%.
- B.Allen: carry share 53.6% season (217 carries), 53.3% last 4; EPA/carry -0.018.
- B.Hall: carry share 37.8% season (153 carries), 40.9% last 4; EPA/carry -0.108.

## Exploitable weaknesses
- Offense EPA/designed run: -0.072 (22/32) season, -0.115 (26/32) last 4. Falsifier: 16/32 or better over Weeks 16–17 on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Falsifier met over Weeks 15–16, so no longer listed: Defense success rate allowed 40.4% (9/32), last 4 39.0% (4/32); Offense sack rate 6.0% (15/32), last 4 5.2% (T-11/32). Two games is a small sample.

## Prop-relevant notes
- G.Wilson leads last-4 targets (26.9%) and had 7 catches on 8 targets for 126 yards in Week 16, when Klubnik took 33 of the 37 dropbacks. M.Taylor (13.0%), Hall (13.0%) and K.Sadiq (12.0%) are close behind each other.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- G.Smith (MCL sprain) has not been ruled out for Week 17; his status is to be decided later in the week. C.Klubnik would start if he sits. (Forbes via Yahoo Sports, 2026-12-28)
- Week 16 official game statuses (final, from the NFL injury report): David Bailey (DE, hamstring) questionable; Tyler Baron (DE, knee) out; Anez Cooper (G, shoulder) out; Dylan Parham (G, knee) doubtful; Jeremy Ruckert (TE, elbow) questionable.
- The Week 17 report was not posted when read on 2026-12-29: NFL.com's Week 17 page still showed the Week 16 report. Week 17 availability is UNVERIFIED unless a dated source above says otherwise.
- On a reserve list (mostly injured reserve) in the nflverse roster file updated 2026-12-29: Arian Smith (WR), Dominic Richardson (RB), Chip Trayanum (RB), Connor Hulstein (TE).
- Check the official NFL injury report for practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 17: vs. MIN, Sunday 2027-01-03 13:00 ET; MetLife Stadium (outdoors). Schedule line: underdog by 4.5, total 37.5. Rest 7 days vs. 8 days. Lines are the schedule file's snapshot at capture time, not a live price.

## Sources
- `../data/new-york-jets.md` (nfl_team_data.py, generated 2026-12-29T14:37:08.953672+00:00) from nflverse play-by-play, schedule and FTN charting; capture URLs, times and sha256 in `../sources/nflverse-source-manifest.json`: all metrics, ranks, usage shares and results. Single-game Week 16 figures and the Weeks 15–16 falsifier ranks were computed from the same captures with nfl_team_data.py's play filter.
- Forbes via Yahoo Sports, Fantasy Football Week 17 Injury Report, 2026-12-28: https://sports.yahoo.com/fantasy/articles/fantasy-football-week-17-injury-034850726.html
- NFL official injury report, Week 16, read 2026-12-29: https://www.nfl.com/injuries/league/2026/REG16
- nflverse 2026 roster file, file updated 2026-12-29: https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_2026.csv
- October baseline: `../new-york-jets.md` and its source list.
