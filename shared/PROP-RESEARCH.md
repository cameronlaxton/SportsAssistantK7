# Prop research: performance against the line (NFL and NBA)

**Effective 2026-12-14.** Props are found and judged by how a player's production compares with
the current line, recently and in situations like this game, plus the game plan and context. Expected
value, devigging and model BET/PASS labels are not part of this workflow; they run only when the user
asks for price math. The earlier model-value version of this guide is archived in
`_archive/model-value-2026-12-14/`.

The tools are the same for every sport:

| Step | NFL | NBA |
|---|---|---|
| 1. Fresh data | `nfl_prediction_engine/update_nfl_data.py` (nflverse play-by-play + `games.csv` captures in `nfl_prediction_engine/team_profiles/<season>/sources/`; prints the latest complete week and pending games, and rebuilds the team data pages in `nfl_prediction_engine/team_profiles/<season>/data/`) | `nba_reasoning_engine/update_nba_data.py` |
| 2. Tagged game logs | `nfl_prediction_engine/nfl_game_logs.py` | `nba_reasoning_engine/nba_game_logs.py` |
| 3. Performance vs the line | `shared/prop_research.py` | the same `shared/prop_research.py` |

Both builders write the same JSON, so `prop_research.py` treats every sport alike. The `shared/`
folder holds everything both sports use: this guide, `prop_research.py`, the optional price tools
(`track_a_evaluator.py`, `sim_toolkit.py`) and their tests. Sport folders hold only what is
specific to one sport (data, builders, profiles). A new tool for one sport needs a counterpart for
the other, or belongs in `shared/`.

## What the user should see

Lead with the picks and any conditions. For each, connect:

1. **The line:** market, line, side, book, price and time seen. Prefer -250 or better and flag
   anything steeper (see "Price preference" below). The price is information, not a filter or a ranking.
2. **Recent form vs the line:** last 5, last 10, season and current role — games, average, median,
   range, over / push / under at the line, and the average's distance from it.
3. **Similar situations vs the line:** every split the data supports that fits this game, each with
   its sample size (see the tag list below).
4. **Opportunity:** targets, routes, carries, pass attempts, team dropbacks (NFL); minutes and
   shot attempts (NBA). Is the volume stable, rising or falling?
5. **Projection (optional, code-computed):** projected volume × production per unit × context,
   and its distance from the line.
6. **Context and game plan:** scheme, how the defense treats this role, injuries and usage
   redistribution, spread/total script, weather, rest, pace.
7. **The call:** strong, solid, lean, watch or pass (conditional when a key input is
   unresolved), the strongest counterargument, and what would change the view.

Rank picks by how consistently the windows clear the line and how well the context supports a
repeat. Examine unders as hard as overs. There is no minimum sample, hit rate or candidate count;
small samples lower confidence and are labeled. Missing prices produce watchlist ideas. Never
invent evidence to fill a quota.

### Price preference: -250 or better

Odds of -250 or better are preferred, not required: -250, -110 and +120 fit, -251 and -300 do not.
This applies to both agents, both sports, every market, and singles meant as parlay legs. No EV,
devigging or implied probability is involved.

- **Two separate judgments.** First, how good is the prediction: performance against the line,
  matchup, projection and evidence. That alone sets the stance (strong, solid, lean) and whether it is a
  pick. Then, is the price attractive: say so beside the pick. A price never raises or lowers the stance.
- **Look inside the range first.** When a line costs more than -250, check the same idea at a price
  that fits: the main line, a less extreme alternate (a higher line for an over, a lower one for an
  under), another book, or the spread instead of a heavy moneyline. Rerun the performance-vs-line
  tables at that line; counts from the easier line do not carry over. If the research supports it, pick it.
- **If the research does not support a line that fits, widen the range.** Give the strongest
  supported line whatever its price, staying as close to -250 as the numbers allow. Do not go to a
  deeper alternate only to raise the hit rate.
- **Flag every pick outside the range.** Write "outside -250" beside its odds, and in the reason say why no line
  that fits was chosen. Never drop the price or mark the pick watchlist to avoid the flag.
- **At -500 or steeper, the pick is a parlay leg, not a single.** Label it "parlay leg" and show it
  paired with another low-risk pick: one the research supports strongly, preferably from another game
  (for the same game, explain how the legs connect). Each leg stands on its own research. If there is no
  good partner, still show the leg and say it needs one; never pad with a weak leg. Log the
  leg as its own entry so it is graded, then the parlay itself when one is suggested in chat. Scheduled runs log
  only the legs and name the partner in the reason. Give a combined price only if a book quotes it.
- **Pass only when the research does not support a confident pick at any line,** never because
  nothing fits the price preference.
- **No price found** is still a watchlist idea.
- **Already logged picks** are never withdrawn or moved to another line because their price got steeper.
- Bets the user supplies are logged as given.

The ledger adds "outside -250", and "parlay leg" at -500 or steeper, wherever it writes out such a pick (`bet_ledger.py add`, REPORT.md, the
evening brief and the recap), and a scheduled run lists new ones in `gaps`. Nothing is blocked.

## Step 2: build tagged game logs

**NFL** (from the repository's `nfl_prediction_engine/` folder):

```powershell
python nfl_game_logs.py --pbp team_profiles/2026/sources/nflverse-pbp-2025-<date>.csv.gz team_profiles/2026/sources/nflverse-pbp-2026-<date>.csv.gz --games team_profiles/2026/sources/nflverse-games-<date>.csv --player G.Kittle --player "J.Daniels@WAS" --next 2026_15_WAS_SF --output review_artifacts/<slate>/game_logs.json
```

The updater captures one season per run into `team_profiles/<season>/sources/`. The 2025
play-by-play used above is the October 19 capture kept in `team_profiles/2026/sources/`; a later
`update_nfl_data.py --season 2025` run would write to `team_profiles/2025/sources/` instead.

Player selectors are play-by-play names (`G.Kittle`), `NAME@TEAM` when a name is shared, or a gsis
id. Add older play-by-play seasons for a longer same-opponent history. Refresh the captures first
if they predate the latest completed games (free nflverse releases; KBA 10).

**NBA** (from `nba_reasoning_engine/`, after `update_nba_data.py`):

```powershell
python nba_game_logs.py --player "Pascal Siakam" --teammate "Tyrese Haliburton" --next-date 2026-12-16 --output research/<slate>/nba_logs.json
```

`--teammate` adds a with/without tag. `--tag-dates LABEL=DATE,DATE` adds any sourced date list as a
boolean tag (for example national-TV dates of a season whose schedule is not downloaded).

**Context tags** written on every game (missing source values stay untagged, never false):

| NFL (`nfl_game_logs.py`) | NBA (`nba_game_logs.py`) |
|---|---|
| `team`, `opponent`, `venue` (home/away/neutral), `division` | `team`, `opponent`, `venue` (home/away/neutral) |
| `prime_time` (kickoff 7 pm ET or later), `slot` (e.g. "Monday night", "Sunday early"), `weekday`, `kickoff_et` | `national_tv`, `tip_et` (when the game is in a downloaded schedule), `weekday` |
| `team_spread` (negative = favored), `spread_role`, `spread_band`, `total_line`, `implied_team_total` | — (use the line and spread from the book for context) |
| `result_margin`, `team_points`, `opponent_points` | `result`, `result_margin`, `team_points`, `opponent_points` |
| `rest_days`, `opponent_rest_days` | `rest_days`, `rest` (back-to-back / 1 day / 2+ days), `back_to_back` |
| `qb`, `opponent_qb`, `coach`, `opponent_coach` | `with:<teammate>` for each `--teammate` |
| `roof`, `surface`, `temp`, `wind` | any `--tag-dates` label |

**Stats:** NFL — targets, receptions, receiving_yards, receiving_tds, longest_reception, air_yards,
rushing_attempts, rushing_yards, rushing_tds, longest_rush, passing_attempts, passing_completions,
passing_yards, passing_tds, interceptions, sacks_taken, scrambles, rushing_receiving_yards,
passing_rushing_yards, anytime_tds, team_pass_attempts, team_dropbacks. NBA — points, rebounds,
assists, threes, pra, pr, pa, ra, steals, blocks, stocks, turnovers, minutes, fgm, fga, fg3a, ftm,
fta, oreb, dreb, plus_minus, double_double, triple_double.

**Gaps:** a team game with no record for the player is listed under `gaps`, never added as a zero.
NFL play-by-play cannot show a player who was active with no target or carry: confirm with snap
counts or a box score, then add a zero game (active) or leave it out (inactive). NBA gaps are games
the player did not play; props on a DNP are void.

Each builder's `--next` / `--next-date` writes the upcoming game's tags as suggested `situations`.

## Step 3: performance vs the line

**Quick mode** (one player, one stat, straight from either builder's output). From
`nfl_prediction_engine/`:

```powershell
python ../shared/prop_research.py --logs review_artifacts/<slate>/game_logs.json --player Kittle --stat receiving_yards --line 52.5 --line 45.5 --suggested --situation qb="Brock Purdy" --volume-stat targets
```

From `nba_reasoning_engine/`:

```powershell
python ../shared/prop_research.py --logs research/<slate>/nba_logs.json --player Siakam --stat points --line 21.5 --suggested --situation "with:Tyrese Haliburton=false" --volume-stat minutes
```

- `--suggested` applies the builder's next-game situations; `--situation TAG=VALUE` adds or
  overrides one. Values: `true`/`false`, numbers, `A,B,C` lists (e.g. a named group of similar
  defenses), or `LO..HI` ranges (e.g. `team_spread=-7..-3`).
- `--volume-stat` adds the projection: `minutes` (NBA), `targets`, `rushing_attempts` or
  `passing_attempts` (NFL). `--volume N --volume-why "..."` sets the volume from current reporting
  (a minutes restriction, a new starter); `--context X --context-why "..."` scales for opponent, pace
  or teammate effects. Every override needs its reason.
- `--current-role` and `--season` default to the latest game's; `--threshold N` adds at-least counts.
- `--markdown` / `--output` save the readable report and the JSON record.

**Full mode** (a JSON board with the analyst's call, prices and context). From `shared/`:

```powershell
python prop_research.py examples/prop_research.synthetic.json --output examples/prop_research.synthetic.result.json --markdown examples/prop_research.synthetic.preview.md
```

The included fixture (one NFL-style and one NBA-style report) is entirely fictional, not picks. A board is `{ "reports": [ ... ] }`; each
report contains:

| Field | Meaning |
|---|---|
| `player`, `stat`, `season`, `current_role`, `as_of` | Identity, season (NFL year or NBA label like `"2026-27"`), explicit comparable role, timezone-aware analysis cutoff |
| `games` | Game records from a builder (or sourced by hand): unique `game_id`, `completed_at`, `season`, `role`, `stats`, `context`, `evidence`, optional `participated` |
| `situations` | Splits to build: `{"opponent": "DAL", "prime_time": true}` or a list of `{"tag": ..., "equals"/"in"/"min"/"max": ..., "label": ...}` |
| `offers` | Quoted lines: `game_id`, `side`, `line`, `odds`, `book`, `evidence`, optional `other_side_odds` |
| `reference_lines` | Lines to compare without a price: `{"label", "line", "source"}` (a book line seen without odds, a named third-party projection) |
| `projection` | Optional `{"volume_stat", "volume", "volume_why", "context", "context_why"}` (see quick mode) |
| `thresholds` | Optional whole-number at-least targets, e.g. 3+ receptions or 20+ points |
| `analyst_view` | The call: `selection`, `stance` (strong/solid/lean/watch/pass), `reason`, `context` (game-plan points), `counterargument`, `falsifier`, `conditions`, `evidence` |
| `critical_inputs` | Key availability facts with status confirmed / unconfirmed / unknown and evidence |
| `forecast`, `value_check`, `disagreement_review`, `shrink_weight` | Optional price math, only when the user asks (`nfl_prediction_engine/NFL-MODELS.md`) |

Evidence records contain `ref`, `kind`, `as_of` and an optional `note`; timestamps need a timezone.
Games not completed by the cutoff, unavailable result evidence and inactive entries are listed as
exclusions. Duplicate games or invalid results are errors, not opinions about the candidate.

**The report shows**, for each line: a table of every window (last 5, last 10, season, current
role, each situation) with games, average, median, range, over / push / under and average vs line;
a lens summary (how many windows have their median and average above the line); the projection's
distance from the line; the per-game detail of each situational split (date, opponent, result,
season, role); at-least counts; recent results and opportunity; prices; key inputs; and notes.

## Reading the numbers honestly

- **Missing is not zero.** Last five means the last five appearances, including a missing result;
  older results are never backfilled. Actual zero games stay in. Inactive games are excluded and
  listed.
- **Define the comparable role** explicitly (starting TE with the current QB; 30+ minute starter
  since the trade), not just a position. If a role change justifies a narrower sample, show the
  broader one too. Builders default the role to team + starting QB (NFL) or team (NBA); refine it.
- **Situational windows span every supplied season.** Check the per-game detail for seasons, roles
  and opponents. Two to six games is normal; such a split supports or tempers the read, it does not
  decide it alone. An untagged game is excluded from that split and counted, not treated as a miss.
- **Windows overlap** (last 5 sits inside last 10), so the lens count summarizes evidence; it does
  not add independent votes.
- **Median vs average:** when they diverge, one big game is driving the average.
- **At-least vs over:** 3+ receptions means X ≥ 3; over 3 means X > 3 and exactly 3 pushes. The
  report keeps at-least counts and exact-line over/push/under separate.
- **Historical counts and percentiles describe the sample.** They are not forecast probabilities or
  guaranteed minimums. The projection is a reference point computed in code, not a probability.
- **Do not cherry-pick.** Never choose windows, exclude games or pick splits to force an answer.

For several legs together (how often they all cleared in the games the players shared, and which
games change result when a line moves), build a local Prop Lab page from the same game logs:
`shared/PROP-LAB.md`.

## Step 4: log and grade every suggestion (`shared/bet_ledger.py`)

Every pick, conditional pick and watchlist idea goes into the suggestion ledger, and is graded
after the game as a **shadow evaluation**: the record exists to learn which kinds of calls hold
up, not to size stakes. One tool covers both sports, props, game bets and parlays.

```powershell
python shared/bet_ledger.py add <slate>.json            # entries: line, side, price if seen, stance, reason, counterargument, falsifier
# Every agent single also needs a projection {value, method}: the stat or total for props and totals,
# the picked team's margin for spreads and moneylines. A pick with conditions is logged as
# status "conditional" (set automatically when status is omitted; any other status is rejected).
python shared/bet_ledger.py close --entry <id> --line 24.5 --odds -115 --other-odds -105 --book DK --seen-at <ISO time> --source "<where>"
python shared/bet_ledger.py settle --logs <builder output>.json        # props and final scores from nba/nfl_game_logs.py
python shared/bet_ledger.py settle --stat <id>=27 --score "2026-12-16:BOS@IND=112-108" --dnp <id> --source "<box score>" --source-at <ISO time>
python shared/bet_ledger.py report --markdown ledger_report.md
```

- In `close`, `--odds` is the closing price of the side we picked and `--other-odds` the opposite
  side's; swapping them reverses the price CLV. `--ledger PATH` goes before the command.
- The ledger is an append-only JSON Lines file of events (suggest, close, settle, void). Its
  default home, `ledger_data/ledger.jsonl`, is git-ignored: picks never go in this public
  repository. The canonical ledger lives in the user's private ledger repository; point
  `BET_LEDGER` or `--ledger` at its `ledger.jsonl`, using the same checkout for both agents and grading.
  Use `agent` (`claude` or `gpt`) on every recommendation and omit `id`. Managed writes lock,
  fast-forward, regenerate REPORT.md, commit only the ledger and report, and push automatically.
  Retry a failed push with the same board. Stop on divergence or dirty ledger files for review.
  The report leads with prediction accuracy. Numeric prop errors stay separate by stat.
  An entry logged without an agent is credited with `bet_ledger.py attribute --entry ID --agent
  claude|gpt --reason ...`, which fills only a missing author and keeps the id and grade. Exact-line comparisons cover singles only.
  A consensus pair counts once in comparisons and twice in combined recommendation totals.
- **Log every call in the same turn it is given.** Every pick, lean, conditional pick and
  watchlist idea given in answer to any prompt goes into the ledger before the reply is sent; a
  pass is not logged. The thread says which entry ids it logged.
- Every entry is graded on whether its side hit, priced or not: hit rate is the primary
  measure. An entry without a price is a watchlist entry (no flat units, same grading); a
  conditional entry carries its conditions. Each needs the reason, the strongest
  counterargument and what would change the view.
- **Structured reasons (required):** `factors` lists what the call leaned on and what cuts
  against it, each with `factor` (short label with the numbers), `kind` (recent_form,
  season_form, situational_split, matchup, role_usage, minutes_volume, injury_availability,
  game_script, pace, rest_schedule, weather, scheme, line_movement, other), `points`
  (toward / against / neutral, relative to the side picked). Explicitly choose `weight`
  (primary / secondary / minor); the ledger defaults omitted weight to secondary for compatibility.
  Include `n` (sample size) whenever the factor relies on a counted sample; omit it for
  qualitative factors without a defined sample. At least one factor must point toward the pick
  and one against.
  Every agent single requires a finite numeric `projection.value` and a `projection.method`.
  Use the prop_research projection where available, otherwise give an evidence-backed estimate
  with its method; if that cannot be supported, skip the call rather than fabricate a number.
  Unattributed singles may omit projection; parlays derive from already-logged singles. The report breaks
  results down by factor kind, direction and weight and shows projection error, so context and
  interpretation can be calibrated, not only hit rate. `annotate` adds them to an entry before
  its result, never after.
- **Scheduled settling:** `python shared/settle_ledger.py` grades every open entry through
  yesterday (US Eastern) from the repository's own data: NBA from the logs
  `update_nba_data.py` wrote (so it runs where the NBA updater runs, after it), NFL from the
  newest nflverse captures. NFL props should carry `selection.log_key`, the play-by-play name
  (`G.Kittle`). Team codes must match the data (NBA `NYK`, `GSW`; nflverse `LA`, `WAS`).
  Entries it cannot grade stay open and are listed. In the daily run, an NBA.com box score that does
  not add up to the confirmed final is replaced by ESPN's for that game; if neither matches, the
  entry stays open.
- **What the game was like** (`shared/game_context.py`): grading saves the actual conditions of every
  game with a graded pick, won or lost, in `context.jsonl` beside the ledger. NFL: weather at kickoff,
  roof, final margin, overtime, pass attempts, rushes, sacks taken and possession per team. NBA:
  possessions against the season average, margin, overtime, back-to-backs, and the picked player's
  minutes and shots against his last 10 this season. REPORT.md shows results by condition.
  - Before a pick, `python shared/game_context.py show --tag rain` (or `wind_15`, `back_to_back`, `low_minutes` and so
    on) lists how earlier picks did in games like it. It leaves out today's slate. Count games, not
    picks: a condition seen in a few games is a note to check, never a reason alone.
  - When a recap confirms a cause the numbers cannot show, such as an injury exit, save it with
    `python shared/game_context.py note --file notes.jsonl` (game, note, https source, optional entry).
- A parlay is logged only from legs that are already logged singles (each must stand on its
  own); same-game legs need a correlation note. Parlays are graded from their legs and reported
  apart from singles; void or push legs drop out and the price is recomputed from the rest.
- **Withdrawn picks and failed conditions are void, wins as well as losses.** Nobody should have
  placed them, so they count in no hit rate. When a condition is that a named player plays or is
  out, also state it as `requires: [{"player": "Full Name", "status": "plays"}]` (or `"out"`; every
  item must hold, and a list of players means any one of them is enough). The grader then checks it
  and voids the pick itself. Any other failed condition is voided by hand with what shows it:
  `bet_ledger.py void --entry ID --kind failed_condition --reason "..." --source "..."`. A condition
  in words that was never confirmed has not failed: the pick stays graded. A `requires` the data
  cannot answer leaves the pick open until someone checks who played, then voids it or settles it
  with `--requires-met ID`. Judge a condition on what was
  known before tip, so low minutes in the game itself never void a pick.
- A pick whose latest review is `unconfirmed` was not cleared before tip: the review could not check
  the players named in `unchecked`. It is graded like any other. Name those players in the falsifier or
  conditions (surnames are enough there; `requires` needs full names) so the review knows whom to check.
- **Bets the user supplies** (pasted from elsewhere, to track under an agent's name) get
  `"from_user": true` on each single. The scheduled review then leaves them alone and they are
  graded as given. If a review already withdrew one, and only when the user asks, put it back with
  `bet_ledger.py reinstate --entry ID [--entry ID ...] --reason "..."`. An agent's own withdrawn
  pick stays void. A failed `requires` still voids a supplied bet.
- A prop on a game the player missed is void, never a zero. An entry without a result stays open.
- Closing-line value (line points and, at an unchanged line, the devigged closing probability
  against the price taken) is computed only inside the grading report. It never appears with a
  pick or ranks one.
- Flat 1-unit profit in the report is bookkeeping for comparing call types, not a stake size.
  Historical results describe the past; thresholds come later, slowly, from this graded record.

## Optional price math (only when the user asks)

Setting `value_check: true` with a `forecast` and both sides' prices runs
`track_a_evaluator.evaluate()` per offer (EV, devig, shrinkage, model verdict; see
`nfl_prediction_engine/NFL-MODELS.md`, KBA 01 and KBA 05). It works for either sport.
The result is shown beside the analyst's call and never rewrites it. Without `value_check`, no EV,
edge or model verdict is computed or displayed.
