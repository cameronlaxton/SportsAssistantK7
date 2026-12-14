# KBA 10 — Data Sources

**Use this file for:** knowing where each input named in `nfl_prediction_engine/nfl_statistical_foundations.md`
and `nba_reasoning_engine/nba_qualitative_metrics.md` actually lives, so retrieval is targeted
rather than a generic search. Availability and access tiers change; verify before relying on any
single one.

**Project access policy:** use free public sources, free data access, and user pastes. Paid APIs
and subscriptions are not required or to be purchased for this workflow. Paid sources listed
below are optional references only; if their evidence is inaccessible, use an accessible source
or mark the input unavailable. The same policy applies to model APIs: use the existing chat/manual
prompt workflow unless the operator explicitly changes the no-paid-API constraint.

---

## 1. Odds, lines, and line movement

| Source | What it gives | Notes |
|---|---|---|
| The sportsbook app or site itself | The price you can actually get | The only price that matters is the one available to you |
| Odds aggregators (OddsPortal, Oddschecker, VegasInsider) | Cross-book comparison | Can lag by minutes; treat as directional |
| Line-movement trackers (DonBest, Unabated) | Opening vs. current, steam moves | Shows whether a line already moved on news |
| Devig calculators (Unabated, Crazy Ninja Odds) | Fair probability from a two-way market | Optional price math only (KBA 01); not part of the default workflow |

**Practical rule:** for anything you are about to bet, get the number from the book you will bet
at. Aggregators are for shopping and for finding the sharpest available reference price.

---

## 2. By sport

### NBA / NCAAB

| Source | Gives | Access |
|---|---|---|
| Basketball Reference | Ratings, pace, Four Factors, game logs, splits | Free |
| NBA.com/stats | Official tracking, lineup data, on/off | Free |
| Cleaning the Glass | Garbage-time-filtered ratings | Subscription; the filtering matters |
| Dunks & Threes | EPM player impact metric | Free tier |
| PBPStats | Possession-level and lineup data | Free tier |
| Team injury reports / NBA official injury report | Status, timestamps | Free; released and updated on a schedule |

The project's own NBA game logs come from free `nba_api` via `update_nba_data.py`
(`data/nba/<season>/game_logs_*.json`); `nba_game_logs.py` tags them (opponent, home/away, rest,
back-to-back, with/without a teammate) and `prop_research.py` builds last 5/10, season and
situational splits against the line. Basketball Reference game logs and split pages are the free
cross-check. National TV and tip time come from the league schedule the updater downloads
(`data/nba/<season>/raw/*/schedule.json`); for games outside a downloaded schedule, take the dates
from the league or network schedule and pass them with `--tag-dates`.

### NFL / NCAAF

| Source | Gives | Access |
|---|---|---|
| rbsdm.com (nflfastR data) | EPA/play, success rate, splits | Free; the standard public EPA source |
| Pro Football Reference | Box scores, game logs, splits | Free |
| NFL Next Gen Stats | Route, coverage, pressure data | Free |
| FTN / DVOA | Opponent-adjusted efficiency | Subscription |
| PFF | Grades, snap counts, pressure | Subscription |
| Official team injury reports | Wed/Thu/Fri practice participation, game status | Free; participation is the signal |
| nflverse play-by-play and `games.csv` (GitHub releases) | Per-play data for game logs; schedule with kickoff time, weekday, division flag, closing spread/total, rest, roof, weather, starting QBs | Free; captured in `team_profiles/<season>/sources/` and read by `nfl_game_logs.py` |
| nflverse snap counts / player stats | Snaps and box-score totals to confirm zero-stat games | Free; needed because play-by-play cannot show a player who was active with no touches |

Situational splits (vs opponent, prime time, home/away, division, spread band, QB) come from
`nfl_game_logs.py` tags. Pro Football Reference game logs and split pages are the free cross-check.

### MLB

| Source | Gives | Access |
|---|---|---|
| FanGraphs | wOBA, wRC+, FIP/xFIP/SIERA, K%, BB%, projections, park factors | Free core, paid tier |
| Baseball Savant | Statcast: xwOBA, barrel rate, hard-hit rate | Free |
| Baseball Reference | Game logs, splits, historical | Free |
| Umpire Scorecards | Home plate umpire zone accuracy and tendencies | Free; directly relevant to K props and totals |
| Daily lineup sources (MLB.com, Rotowire) | Confirmed lineups, starters | Free |
| Bullpen usage trackers | Who threw, and how much, the last few days | Often the most underpriced input |

### NHL

| Source | Gives | Access |
|---|---|---|
| MoneyPuck | xG, GSAx, win probabilities | Free |
| Natural Stat Trick | 5v5 rates, Corsi/Fenwick, on-ice | Free |
| Daily Faceoff | **Confirmed starting goalies**, line combinations | Free; check every time |
| Evolving Hockey | Advanced models, RAPM | Subscription |

### Soccer

| Source | Gives | Access |
|---|---|---|
| FBref | xG, npxG, shot data, per-90 rates | Free |
| Understat | xG by match and player | Free |
| WhoScored | Match stats, referee statistics | Free |
| Transfermarkt | Squads, injuries, suspensions | Free |
| League official sites | Confirmed lineups ~1 hour before kickoff | Free |

Referee card rates are the highest-value soccer-specific lookup and are available on WhoScored and
similar sites.

### Tennis

| Source | Gives | Access |
|---|---|---|
| Tennis Abstract | Surface-specific Elo, match stats, serve/return splits | Free |
| Ultimate Tennis Statistics | Elo variants, detailed splits | Free |
| ATP / WTA official | Draws, schedules, rankings | Free |

### Golf

| Source | Gives | Access |
|---|---|---|
| DataGolf | Strokes gained, predictive model, course fit, wave analysis | Subscription; best in class |
| PGA Tour official stats | Strokes gained components | Free |
| Weather services | Wind by tee time, for wave edges | Free |

### MMA / Boxing

| Source | Gives | Access |
|---|---|---|
| UFC Stats | Strike and grappling rates, career logs | Free |
| Tapology / Sherdog | Records, short-notice info, camp news | Free |
| FightMatrix | Rating systems | Free |

### Esports

| Source | Gives | Access |
|---|---|---|
| HLTV (CS) | Map-specific stats, roster history, ratings | Free |
| Liquipedia | Rosters, tournament context | Free |

---

## 3. Weather

| Source | Use |
|---|---|
| weather.gov (US National Weather Service) | Authoritative forecasts |
| Windy.com | Wind speed and direction detail, which is the variable that matters |
| Ballpark-specific forecasts | MLB wind direction relative to the park's orientation |

For MLB, wind *direction relative to the park* is what matters, not raw speed. For NFL, sustained
wind above 15 mph is the threshold worth acting on.

---

## 4. Retrieval discipline

1. **Prefer primary and official sources** for status information: team injury reports, league
   sites, confirmed lineups. Aggregators and social media are faster but wrong more often.
2. **Timestamp everything.** An injury report from this morning may already be stale.
3. **Cross-check anything surprising** against a second source before acting on it. A single
   report of a star being out is the kind of thing that turns out to be wrong.
4. **Prefer the process metric** when both are available: xG over goals, FIP over ERA, EPA over
   yards.
5. **Note which league season the data covers.** Early-season pages sometimes still display prior
   season figures, and this is a common and silent source of error.
6. **If a source cannot be reached, say so** rather than substituting a remembered value.

### When web evidence counts as verified

Verification applies to a specific factual claim, not to a whole website or to an LLM's
interpretation of it. A free web lookup or attributable user paste can be marked `verified` when:

- The actual page/report or pasted source excerpt is available and directly supports the claim.
  A search snippet, AI summary, headline alone, or inaccessible citation is only a discovery lead.
- The publisher/author and source URL (or identifiable report/book for a paste) are recorded,
  along with the supporting excerpt/table and retrieval time with timezone.
- The game, player/team, season, statistical window, and units match the claim. Record the source's
  publication/update time and the information's effective time where available. For historical
  statistics a named season/window is sufficient temporal context; it must remain labeled historical.
- Time-sensitive injury, lineup, minutes-restriction, and odds claims have an effective/as-of time
  appropriate to the game and pass the configured freshness check. Also check for superseding news;
  being inside a fixed age limit alone does not establish that a report is still current.
- Official league/team reports and the sportsbook's own quote are preferred. Named, accountable
  reporters can support attributed factual reports; surprising, disputed, or materially conflicting
  claims need a second independent source or authoritative resolution. Syndicated copies are not
  independent confirmation. Keep unresolved conflicting alternatives visible.

A report can verify that a coach or reporter described a coverage; it does not independently
prove the coverage will be used in this matchup. Preserve attribution, scope, and any uncertainty.
Unsupported tactical inference remains `UNVERIFIED` even when its underlying statistics are verified.
User-supplied odds are admissible with book, selection, line, price, and as-of time; identify them as
user-supplied and have the operator reconfirm availability before placement.

For the NBA engine, free web research may occur before or between reasoning stages. Admit checked
evidence to a new version of the fact packet before relying on it, preserve the source snapshot,
and rerun affected reasoning. A URL appended to an already-written thesis does not validate it.
Keep market-bearing news out of stages intended to be market-blind, or label those stages exposed
and rerun them with a clean input set if a blind comparison is still needed.

---

## 5. Minimum viable lookup per bet

If you only make five lookups before a bet:

1. Current line at the book you will use
2. Injury/lineup confirmation for both sides, with a timestamp
3. Up-to-date player game logs (for props) or team results (for sides and totals), including the
   latest completed games, so recent and situational windows can be built against the line
4. Game-plan context: both teams' profiles and any sourced scheme or usage news
5. The sport-specific critical input: goalie (NHL) · starters and bullpen (MLB) · wind (outdoor) ·
   referee (soccer cards) · umpire (MLB strikeouts) · spread and blowout risk (NBA props)
