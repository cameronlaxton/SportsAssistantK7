# Tampa Bay Buccaneers — Current-Season Profile (2026)
_Data: data/tampa-bay-buccaneers.md built 2026-12-16T17:33:31-05:00, through Week 14, 13 games (5-8). Last reviewed 2026-12-16._

Baseline: the October release profile `../tampa-bay-buccaneers.md` (Weeks 1–4) stays as history; where it disagrees with this file, this file is newer.

## Form
- Record 5-8; points per game 22.8 for, 22.4 against. Season EPA/play -0.024, 24/32 on offense and EPA/play allowed -0.038, 7/32 on defense; last 4: EPA/play +0.086, 7/32, EPA/play allowed +0.147, 30/32.
- 5-8; the defense has collapsed over the last 4 (EPA/play allowed 30/32 vs 7/32 for the season) while the offense improved (7/32 last 4).

## Offensive identity
- Passing: EPA/dropback -0.061, 26/32 (last 4: EPA/dropback +0.107, 11/32); Sack rate allowed 9.1%, 30/32.
- Running: EPA/designed run -0.001, 10/32 (last 4: EPA/designed run +0.008, 9/32); Success rate 43.2%, 21/32; Explosive play rate 7.8%, 22/32.
- Style: Pass rate over expected (pp) -7.3, 30/32, Offensive plays per game 66.5, 7/32 (last 4: Pass rate over expected (pp) -2.4, 20/32). Style ranks are hypotheses: game script and quarterback changes move both.
- B.Mayfield at +0.099 EPA/dropback over the last 4; B.Irving carries 87.9% of last-4 runs, the highest share in this build.

## Defensive identity
- Pass defense: EPA/dropback allowed -0.057, 6/32 (last 4: EPA/dropback allowed +0.146, 22/32); Sack rate (defense) 5.0%, 29/32.
- Run defense: EPA/designed run allowed -0.045, 14/32 (last 4: EPA/designed run allowed +0.101, 29/32); Success rate allowed 43.0%, 12/32; Explosive play rate allowed 7.6%, 9/32; Takeaways per game 1.85, 2/32.
- Run defense fell to 29/32 over the last 4 (EPA/designed run allowed +0.101) after 14/32 for the season. Coverage shell and blitz labels are UNVERIFIED here: play-by-play does not chart them.

## Usage and quarterback
- B.Mayfield: 328 dropbacks in 10 games, -0.063 EPA/dropback; last 4: 168 dropbacks, +0.099.
- J.Daniels: 107 dropbacks in 4 games, -0.176 EPA/dropback; last 4: 0 dropbacks.
- E.Egbuka: target share 21.5% season (81 targets, 11 games), 18.6% last 4; air-yards share 27.8%.
- C.Otton: target share 16.8% season (63 targets, 12 games), 17.2% last 4; air-yards share 16.0%.
- C.Godwin: target share 14.4% season (54 targets, 12 games), 11.0% last 4; air-yards share 9.4%.
- T.Hurst: target share 13.3% season (50 targets, 12 games), 17.2% last 4; air-yards share 26.2%.
- B.Irving: carry share 69.8% season (247 designed runs), 87.9% last 4.
- K.Gainwell: carry share 18.9% season (67 designed runs), 4.4% last 4.
- A last-4 share of 0% means no target or carry was recorded, which usually means the player did not play: check availability rather than reading it as a role.

## Exploitable weaknesses
- Explosive play rate 7.8%, 22/32 (last 4: Explosive play rate 6.1%, 31/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Sack rate allowed 9.1%, 30/32 (last 4: Sack rate allowed 8.9%, 25/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- EPA/play allowed -0.038, 7/32 (last 4: EPA/play allowed +0.147, 30/32). Falsifier: the rank is 16/32 or better over the next two games on a normal sample (20+ dropbacks or 15+ designed runs a game).
- Defense over the last 4: EPA/play allowed +0.147 (30/32).

## Prop-relevant notes
- Irving's role is near total; E.Egbuka, C.Otton and T.Hurst split the last-4 targets (17%–19%).
- Judge any prop against the line with shared/prop_research.py; nothing here is a pick.

## Availability
- B.Irving was named in Yahoo Sports' Week 15 injury report roundup; status UNVERIFIED.
- Check the official NFL injury report for the Week 15 practice designations before using any usage share above: https://www.nfl.com/injuries/

## Next game
- Week 15, 2026-12-20 13:00 ET, vs NO (nflverse schedule).

## Sources
- Yahoo Sports, "NFL Injury Report, Week 15", https://sports.yahoo.com/fantasy/article/nfl-injury-report-week-15-latest-news-updates-for-jahmyr-gibbs-patrick-mahomes-trevor-lawrence-and-more-for-fantasy-football-playoffs-133818976.html, read 2026-12-16.
- nflverse play-by-play `nflverse-pbp-2026-2026-12-16.csv.gz` and schedule `nflverse-games-2026-12-16.csv` (see `../sources/*.metadata.json` for URL, retrieval time and sha256), via `../data/tampa-bay-buccaneers.md` built 2026-12-16T17:33:31-05:00: all metrics, ranks and usage shares.
- October baseline: `../tampa-bay-buccaneers.md` and its source list.
