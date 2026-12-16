# Detroit Lions — Current-Season Profile (2026)
_Data: data/detroit-lions.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (10-3). Last reviewed 2026-12-16._

Baseline: the October release profile `../detroit-lions.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 10-3; points per game 28.8 for, 22.7 against. Season EPA/play +0.126, 2/32 on offense and EPA/play allowed +0.060, 25/32 on defense; last 4: EPA/play +0.148, 4/32, EPA/play allowed +0.056, 18/32.
- 10-3 on a top-4 offense across the board (EPA/play 2/32 season, 4/32 last 4; giveaways T-1/32).

## Offensive identity
- Passing: EPA/dropback +0.189, 2/32 (last 4: EPA/dropback +0.184, 4/32); Sack rate allowed 5.5%, 11/32.
- Running: EPA/designed run +0.024, 4/32 (last 4: EPA/designed run +0.082, 3/32); Success rate 50.5%, 2/32; Explosive play rate 11.1%, 1/32.
- Style: Pass rate over expected (pp) +0.6, 11/32, Offensive plays per game 66.0, 9/32 (last 4: Pass rate over expected (pp) +3.6, 6/32). Style ranks are hypotheses: game script and quarterback changes move both.
- J.Goff (+0.189 EPA/dropback) and the league's most explosive offense (11.1%, 1/32); J.Gibbs carries 55.0% of last-4 runs.

## Defensive identity
- Pass defense: EPA/dropback allowed +0.080, 22/32 (last 4: EPA/dropback allowed +0.041, 16/32); Sack rate (defense) 7.9%, 4/32.
- Run defense: EPA/designed run allowed -0.033, 18/32 (last 4: EPA/designed run allowed +0.032, 25/32); Success rate allowed 46.8%, 25/32; Explosive play rate allowed 7.8%, 12/32; Takeaways per game 0.92, T-24/32.
- The defense is the weak side: success rate allowed 28/32 and EPA/designed run allowed 25/32 over the last 4. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- J.Goff: 455 dropbacks in 13 games, +0.189 EPA/dropback; last 4: 130 dropbacks, +0.180.
- A.St. Brown: target share 30.4% season (129 targets, 13 games), 30.6% last 4; air-yards share 33.9%.
- J.Williams: target share 18.4% season (78 targets, 13 games), 20.2% last 4; air-yards share 34.2%.
- S.LaPorta: target share 17.6% season (75 targets, 13 games), 17.7% last 4; air-yards share 16.1%.
- J.Gibbs: target share 16.0% season (68 targets, 12 games), 12.1% last 4; air-yards share 0.9%.
- J.Gibbs: carry share 72.5% season (261 designed runs), 55.0% last 4.
- S.Vaki: carry share 16.4% season (59 designed runs), 20.7% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Success rate allowed 46.8%, 25/32 (last 4: Success rate allowed 48.9%, 28/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/play allowed +0.060, 25/32 (last 4: EPA/play allowed +0.056, 18/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/designed run allowed -0.033, 18/32 (last 4: EPA/designed run allowed +0.032, 25/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defensive success rate allowed: 48.9% (28/32) over the last 4.

## Prop-relevant notes
- A.St. Brown has 30.6% of last-4 targets; J.Williams carries the air yards (34.2%). Gibbs' Week 15 status was in the news.
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- J.Gibbs was named in Yahoo Sports' Week 15 injury report roundup; status UNVERIFIED until the official report.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 20:20 ET, at MIN (nflverse schedule).

## Sources
- Yahoo Sports, "NFL Injury Report, Week 15", https://sports.yahoo.com/fantasy/article/nfl-injury-report-week-15-latest-news-updates-for-jahmyr-gibbs-patrick-mahomes-trevor-lawrence-and-more-for-fantasy-football-playoffs-133818976.html, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/detroit-lions.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../detroit-lions.md` and its source list.
