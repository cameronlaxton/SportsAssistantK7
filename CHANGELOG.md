# Changelog

## 2026-12-16 — Suggestion ledger

- New `shared/bet_ledger.py` (both sports): logs every pick, conditional pick and watchlist idea
  (props, spreads, totals, moneylines, team totals) and anchor/multi-leg parlays built from logged
  singles; settles them from `nba_game_logs.py` / `nfl_game_logs.py` output or a sourced box
  score; records closing lines; reports shadow results by sport, market, stance and status, with
  parlays apart from singles.
- Closing-line value, including the power devig of closing prices, lives only in the grading
  report (approved 2026-12-14); it never appears with a pick.
- Ledger data defaults to the git-ignored `ledger_data/`; picks stay out of the public repo.
- Every entry is graded on whether its side hit, priced or not; watchlist entries count fully.
- Required structured `factors` (kind, toward/against, weight, sample size) and optional
  `projection` on every entry; the report breaks results down by factor and shows projection
  error. `annotate` adds them before a result.
- `shared/settle_ledger.py`: scheduled settling from the repo's own NBA logs and nflverse captures.
- Guide: `shared/PROP-RESEARCH.md` Step 4. Tests: `shared/tests/test_bet_ledger.py` (fictional).

## 2026-12-14 — Performance against the line, shared tools, public repository

### Why

Bets used to be found and ranked by expected value: devigged prices, shrinkage, edge thresholds
and a model BET/PASS label. The new standard judges every bet by **how the player's or team's
actual production compares with the current line**, recently and in situations like this game,
plus the **game plan and context** that say whether it should repeat. Price math still exists, but
only when explicitly asked for. Pre-change copies of the 20 affected files are in
`_archive/model-value-2026-12-14/`.

### How analysis works now

- **Evidence:** last 5, last 10, season and current-role windows, and situational splits. The
  splits cover same opponent, prime time or national TV, home/away, division, rest or
  back-to-back, favorite/underdog and spread band, same quarterback, with/without a key teammate,
  and groups of similar defenses.
- **What every window shows against the line:** games, average, median, range,
  over/push/under, and the average's distance from the line. A short summary says how many
  windows have their median and average above or below the line.
- **Context layered on top:** scheme, how the defense treats the role, injuries and usage shifts,
  the expected script from the spread and total, weather, rest and pace.
- **The call:** strong / solid / lean / watch / pass, conditional when key availability is
  unresolved, with the strongest counterargument and what would change the view. A missing line
  makes it a watchlist idea.
- **Honesty rules kept:** missing is not zero, sample sizes are shown beside every split, no
  cherry-picking, historical hit counts are not probabilities, and no "+EV" claims.

### Guidance rewritten

- `AGENTS.md`; `_core_kb/` KBA 00, 02 (now "Form, Recency, and Situational Splits"), 03, 07, 09,
  10 and 11 (new paste-in assistant instructions); optional-use notes added to KBA 01 and 08.
- `nba_reasoning_engine/NBA-OPERATING-GUIDE.md` (matchup and best-N workflows use the shared tools).
- `nfl_prediction_engine/NFL-MODELS.md`: models are optional, and the ratings projection is one
  context lens.
- KBA 05 and 06: KBA 06's general prop recipe is now line, recent, situational, opportunity and
  projection, context, call.

### Tools

- **`shared/prop_research.py` (report 2.0.0)** works for any sport. It covers situational splits
  from game-log tags, line comparison at each line, reference lines without prices, an optional
  volume × rate projection, an analyst call with game-plan context, and a quick command-line
  mode (`--logs --player --stat --line --suggested --situation --volume-stat`). It reports games
  left out by the analysis cutoff, and per-game split detail is capped at 12 in the readable
  report (the JSON keeps every game). EV runs only with `value_check`.
- **`nfl_prediction_engine/nfl_game_logs.py` (new):** per-player NFL game logs from free nflverse
  play-by-play and `games.csv`. Tags cover opponent, venue, prime time (kickoff 7 pm ET or
  later), slot, division, spread, implied total, result, rest, QB, coach, roof and weather.
  Games with no play-by-play event are listed as gaps, never zeros.
- **`nba_reasoning_engine/nba_game_logs.py` (new):** the NBA counterpart, with the same output
  format. Tags cover opponent, venue, result, rest and back-to-back, national TV and tip time
  (from the downloaded league schedule), with/without named teammates, and custom date groups.
  Missed games are gaps.
- **Retired:** `nba_prop_projection.py` (its role is covered by the two builders plus
  `prop_research.py`); archived.
- **New `shared/` folder** for everything both sports use: `prop_research.py`, `PROP-RESEARCH.md`
  (formerly `nfl_prediction_engine/NFL-PROP-RESEARCH.md`), the optional price tools
  `track_a_evaluator.py` and `sim_toolkit.py`, their tests and a fictional example board. Sport
  folders now hold only sport-specific data, builders and profiles. Rule: a tool for one sport
  needs a counterpart for the other, or it belongs in `shared/`.

### Verification

- **Tests:** root 6, shared 73, NFL 328, NBA 14, all passing, plus the 50-check `sim_toolkit`
  self-test.
- **Real-data checks:** `nfl_game_logs.py` on the Oct 19 nflverse captures and `nba_game_logs.py`
  on the 2025-26 logs, each fed through `prop_research.py` from its sport folder.
- **Freshness inventory** (`MANIFEST.md`/`.json`) regenerated, now including `shared/`.

### Repository

- Published publicly at https://github.com/cameronlaxton/SportsAssistantK7.
- **Kept out of git:** Python environments, the bundled runtime, NBA raw data (re-fetched by
  `update_nba_data.py`), and saved copies of third-party web pages and screenshots
  (copyright/terms). Their hashes and retrieval metadata are committed.
- No Omega references; no secrets found.

### Known gaps

- **Stale data:** NBA logs on disk are 2025-26 only (fetched 2026-10-19); NFL captures are dated
  2026-10-19. Refresh both before live use.
- **Dated scripts:** older scripts in `nfl_prediction_engine/` and `review_artifacts/` predate
  `shared/` and need `..\shared` on `PYTHONPATH` to rerun (see `NFL-MODELS.md`). The two dated
  NBA research scripts import the retired projection tool.
- **Legacy names:** `track_a_evaluator.py` keeps its legacy name. KBA 05 and 06 cover both sports
  but still sit in `nfl_prediction_engine/`.
- **Data limits:** NFL play-by-play cannot show an active player with no target or carry
  (confirm before adding a zero). NBA national-TV tags exist only for seasons whose schedule has
  been downloaded.
