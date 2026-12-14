# Seattle at Denver — October 15, 2026
Research checked October 13, 2026, approximately 15:11 EDT (America/Indianapolis, UTC-04:00).

Analyst conclusion: Seattle slight winner lean in a competitive game with limited sustained offensive efficiency. This is a qualitative script, not a numerical score forecast.

## Ranked analyst candidates
1. J.K. Dobbins under 49.5 rushing yards or higher: watchlist preference. Hello Rookie currently displays under 47.5 at -114 without naming the executing sportsbook in accessible text. The current lower line is only a lean; the 49-yard Week 3 result loses at 47.5 and wins at 49.5. Recheck Seattle defensive personnel, particularly Leonard Williams.
2. Seattle moneyline: conditional lean. SportsLine reports DraftKings -155; BetUS directly displayed -150 earlier in this session. Require JSN normal participation and reassess Surtain/Hufanga/Moss status. Denver pressure and Darnold turnovers are the strongest countercase.
3. Bo Nix under 206.5 passing yards: watchlist/lean. Hello Rookie displays -125, but no named executing book is visible. Recent efficiency supports the direction; a large Seattle lead could add passing volume. Last ten is a materially stronger countercase than last five.
4. JSN 75+ receiving yards or 5+ catches: conditional alternate-line watchlist. No verified alternate price. Require normal routes/health and compare the price with the main 89.5/90.5-yard market. These alternatives are candidates, not two independently valued bets.

No full-game total recommendation at the checked 40.5–41.5 range. A defensive script is not enough after the number drops; defensive back absences and short fields can invalidate an under.

## Current evidence
- Official Seattle Monday October 12 estimated practice report: JSN ankle LP; Leonard Williams ankle LP; Charbonnet knee LP and coach says unlikely to return this week. Neither team practiced Monday.
  https://www.seahawks.com/news/week-6-injury-report-seahawks-at-broncos
- Official Denver Monday October 12 report: Surtain and Hufanga estimated DNP; Moss estimated LP. These are not final game designations.
  https://www.denverbroncos.com/news/injuryreport/injury-report-cb-riley-moss-listed-as-limited-participant-on-initial-practice-report-ahead-of-week-6-game-vs-seahawks
- NWS Denver: showers and daytime wind forecast Thursday; Thursday night 30% showers. No verified kickoff-hour sustained wind used as an adjustment.
  https://forecast.weather.gov/MapClick.php?lat=39.7392&lon=-104.9903
- SportsLine rechecked around 15:11 EDT: DraftKings SEA ML -155, SEA -3 -102; FanDuel under 41.5 -120. These are reported named-book quotes, not a same-book paired market.
  https://www.sportsline.com/nfl/game-forecast/NFL_20261015_SEA%40DEN/prop-picks/
- Hello Rookie rechecked around 15:11 EDT: Dobbins under 47.5 -114; Nix under 206.5 -125; JSN over 89.5 -113 / under 90.5 -114. Opposing displayed lines differ and executing books are not named in accessible text. No clean two-way devig assembled.
  https://hellorookie.com/odds/nfl/seahawks-vs-broncos/

## Reproducible production
See research-input.json, prop-research.json and prop-research.md. prop_research.py ran with the project's compatible local numeric dependencies. No production outcomes were missing for the three players. JSN Week 5 targets and prior-season targets remain missing; no blanks converted to zeros. Last ten includes prior-season postseason appearances. Comparable JSN current-QB role is Weeks 3–5; broader season includes Weeks 1–2.

The Nix Week 3 official passing attempts (34) supersede the prior locally derived PBP count (36). Current official player logs are the source for 2026 production. Dobbins last-ten under-50 support is 5/10, not the recent 4/5. Nix under-206.5 is 3/5 and 5/10. JSN 75+ is 5/5, 7/10, and 3/3 with Darnold's full-game 2026 starts; 5+ catches is 5/5, 8/10, 3/3.

Model-value status: not evaluated for all candidates. No independent forward prop distribution or current before-Week-6 team ratings were supplied. Historical hits are not forecast probabilities. No computed positive-EV or model-qualified BET claim.

## Freshness
Profiles are the October 7 release, with main Weeks 1–4 statistics and older Weeks 1–3 Sharp windows. Live Week 5 logs and October 12 availability supersede those parts of the historical profiles. The saved ratings are before Week 5. Existing profile/statistical releases were not changed. File integrity and release recheck are recorded separately in freshness-ledger.json.

