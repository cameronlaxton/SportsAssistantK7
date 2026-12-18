# Prop Lab: several legs against chosen lines, in the games they shared

Prop Lab is a local research page. It takes one to six player legs, finds the past games where
every leg's player played, and shows how often each leg, and all of them together, cleared the
lines you set. Pick players from both teams of a matchup, add or remove legs, change a line, lock a
leg or flip it between N+, over and under, and the page names the games that change result. It
works for NBA and NFL alike.

It is a companion to `prop_research.py`, not a replacement: one leg's full performance-vs-line
report (windows, situations, projection) still comes from `prop_research.py`. It never reads or
writes the picks ledger.

| Piece | File |
|---|---|
| Engine and command line | `shared/prop_lab.py` |
| Page (filled with the snapshot) | `shared/prop_lab_template.html`; ship the two together |
| Tests | `shared/tests/test_prop_lab.py`, plus builder hand-off tests in each engine's `test_*_game_logs.py` |

## The daily NBA slate page

One bookmarked page holds the day's whole NBA slate:

```
file:///C:/Users/camer/Documents/betting-kb/_analysis_runtime/prop-lab/today/prop-lab.html
```

The grading run of `shared/daily.py` (the K7-grading task, 10:17 AM ET, after the 9:00 AM NBA
refresh; again at 10:47 AM, 11:47 AM and 2:47 PM ET) rebuilds it from the production clone's local data once
grading is done:

```
python nba_reasoning_engine/nba_game_logs.py --slate <today> --output _analysis_runtime/prop-lab/today/logs.json
python shared/prop_lab.py build --logs _analysis_runtime/prop-lab/today/logs.json --out _analysis_runtime/prop-lab/today
```

- `--slate` uses the US Eastern tip date. If NBA and ESPN schedules both cover that date,
  the builder uses the schedule from the game-log provider. It uses the other schedule only
  when the preferred one has no games that day.
- For NBA logs, the newest roster snapshot (`raw/<stamp>/all_players.json`) supplies the slate
  teams' players who have game logs. With ESPN logs, no roster, or no overlap between roster and
  log IDs, each player's latest logged team determines eligibility. The page flags an incompatible
  roster. Only its source and retrieval time pass through in `slate.ignored_roster`. The output
  includes the date, games, tip times and any usable roster entries for those teams. Logs cover
  every downloaded season (two in 2026-27).
- `build` needs no `--leg` for slate logs. Each game becomes a matchup with its own starting legs:
  the home team's top two players by usage, and the away team's top player when that player shares
  at least five games with both, else the home team's third. Each leg is the sport's lead stat
  (points) at the median of the player's played games, rounded half up, as N+. A game with no
  logged players is skipped and named in `lab.json`.
- Explicit `--leg` values must fit one playable matchup using the players' current teams.
  The page opens on that game and restores those legs when you return to it. An optional
  `--matchup` selects the opening game and must agree with any explicit legs.
- The page's header carries a **matchup menu** (away at home, tip time ET). Picking a game resets
  the legs to its starting legs and fills the player menus with its two teams. Each game's starting
  legs are checked against the stored results the first time it is opened.
- **Link to the Picks dashboard.** When the worker config (`config.json` beside the worker logs) holds
  `picks_url`, the header shows a "Picks dashboard" link to that https address
  (`prop_lab.py build --picks-url`; anything but a plain https address is refused). The Picks page
  is public and this page is a local file, so the link goes one way only: a browser does not open a
  `file://` page from an https page, and the public page must not carry this PC's paths.
  `install_daily.ps1 -PicksUrl <address>` sets it and keeps it across reinstalls.
- A day with no NBA games leaves the previous page in place; the page then says **Earlier slate**
  with its date. A failed rebuild is logged in `prop-lab.log` beside the worker config and never
  fails grading. The page is swapped in whole, so an open tab never reads a half-written file.
- Size on the 12-game Dec 18, 2026 slate: about 410 players, a 4.3 MB page (`lab.json` 18 MB,
  `logs.json` 35 MB), about 10 seconds to build, under half a second to open.

The NFL builder has the same `--slate YYYY-MM-DD` (players whose latest play-by-play game was for
one of the gameday's teams, with names from play-by-play). No NFL page is scheduled.
Both builders keep one entry per player ID on a slate. The first explicit selector from
`--player` or `--players-file` takes precedence over an automatically added ID.

## Build a lab for a matchup

1. List both teams' roster players (NBA: the roster snapshot `update_nba_data.py` saves as
   `data/nba/<season>/raw/<stamp>/all_players.json`):

   ```
   python shared/prop_lab.py selectors --roster nba_reasoning_engine/data/nba/2026-27/raw/<stamp>/all_players.json \
       --team LAC --team IND --out _analysis_runtime/prop-lab/<date>-<name>/players.txt
   ```

   NFL has no roster capture in the repo; pass `--sport NFL` and a plain roster file
   (`{"source": ..., "retrieved_at": ..., "players": [{"id": "<gsis id>", "name": ..., "team": ...}]}`)
   and it prints gsis ids, which `nfl_game_logs.py --player` accepts.
2. Build tagged game logs for those players with the sport's builder (`PROP-RESEARCH.md`, Step 2).
   Both builders take `--players-file` (one selector a line; `#` comments and blank lines skipped)
   besides `--player`:

   ```
   python nba_reasoning_engine/nba_game_logs.py --players-file _analysis_runtime/prop-lab/<date>-<name>/players.txt \
       --next-date <game date> --output _analysis_runtime/prop-lab/<date>-<name>/logs.json
   ```

3. Build the lab into the same folder. `--leg` sets the starting selections; every resolved
   player in the logs joins the player pool the page offers:

   ```
   python shared/prop_lab.py build --logs _analysis_runtime/prop-lab/<date>-<name>/logs.json \
       --roster nba_reasoning_engine/data/nba/2026-27/raw/<stamp>/all_players.json --matchup "LAC at IND" \
       --leg "Pascal Siakam:points:20+" --leg "Andrew Nembhard:assists:o4.5" --leg "Siakam:rebounds:u7.5" \
       --out _analysis_runtime/prop-lab/<date>-<name>
   ```

4. Open `prop-lab.html` in a browser. `lab.json` beside it is the snapshot the page was built from.

`--leg` is `PLAYER:STAT:LINE`. PLAYER is the builder selector, the name (a unique part is
enough) or the player id. STAT is any stat the builder wrote (`points`, `pra`, `receptions`,
`receiving_yards` ...). LINE is `N+` (at least N), `oX` (over X) or `uX` (under X). Repeat
`--logs` for several builder runs of one sport, and `--season` to keep only some seasons. A player
with no games left after `--season` is left out of the lab and named in the header.

`--roster` is optional. Without it, a player's current team is the team of their latest game.
`--matchup` (`AWAY at HOME`, or `A v B` for a neutral site) is optional too: without it the lab
uses the next game the builder found (`--next-date` / `--next`) when every player who has one
agrees on it and both of its teams have players in the pool.

The command refuses to write inside a Git working tree unless Git ignores both files it writes
there, so labs do not end up in commits. It never reads or writes the picks ledger and logs nothing.

## What the page shows

- **Header:** on a slate page, the matchup menu under the title. Then seasons, the last completed
  game and when the logs were retrieved; **Data details** folds the source, when the lab was built,
  the player pool by team and the roster snapshot with its retrieval time. A chip
  says **Current**, **Stale input** (logs older than 36 hours for NBA or 8 days for NFL when the
  lab was built), **Earlier slate** (a slate page whose date is before today in US Eastern time) or
  **Unavailable**. With several `--logs` inputs the oldest one decides. The
  status line also names roster players with no game logs in the lab and selectors the builder
  could not resolve.
- **Tiles:** of the games shown, how many cleared every leg, missed one leg, or missed two or more.
  Games where a leg pushed and none missed are counted apart.
- **Window:** the latest 5, the latest 10 or all shared games.
- **Legs toolbar:** a player search, **Add leg** (up to six) and **Original targets**.
- **Leg cards:** the player menu, stat, line type and line; a lock; a remove button; one bar per
  game against the line; the leg's count in the shared games and over all the player's own games;
  mean and median; a note when the roster team differs from the latest game's team or the games
  span more than one team.
- **Shared-game history:** shown only when some pair of leg players has fewer than five shared
  games. For each pair: how many games both played (any line or stat), split into games as
  teammates and as opponents; for players on different current teams, how many times those teams
  met in the snapshot. A pair with none is marked **None**, under five **Limited**.
- **Alternate lines:** five nearby lines for one leg, each with the games where every leg cleared
  and the games where that leg alone cleared.
- **Original vs current:** the games gained and lost against the starting lines, the last change
  (including legs added or removed), and the legs that alone blocked a game.
- **Game log:** every shared game, newest first, with each leg's value and result, and the excluded
  games with their reasons.

## Player pool and selection

- **Pool vs starting selections.** The pool is every player the builder resolved in the inputs
  (minus players with no stat values after the season filter). The `--leg` values are only the
  starting legs; the page can replace, add or remove legs from the pool.
- **Grouping.** The player menu has one group per team: the matchup's teams first (away, home),
  then the starting legs' teams, then any other team. Each team lists **rotation** players first,
  then the rest of the roster. Every pool player stays selectable.
- **Rotation** is a menu order, not a projection. NBA: averaged 15+ minutes over their last 10
  games played. NFL (no minutes in play-by-play logs): an event in 3 of the team's last 4 games
  in the lab. Both also need a played game within 21 days of the lab's last completed game.
- **Search** narrows every leg's menu by name, or by team code typed in full; a leg's own player
  always stays listed. **Add leg** takes the first search match, else the first rotation player
  not yet in a leg.
- **Current team vs history.** The current team comes from the roster snapshot, matched on the
  player id; a player missing from the roster keeps the team of their latest game. Every game keeps
  the team the player was on that night, so a traded player's old games count as games for the
  old team, and an opposing pair can share games from before a trade. If no roster id matches a
  game-log id (nba_api and ESPN ids differ), the header says so and every team comes from the games.
- **Duplicates.** A leg is identified by player and stat. The same player can carry several legs
  with different stats; a second leg on the same player and stat is refused (by `build`, and on
  the page, where the stat is greyed out and a message says why), whatever its line.
- **Limits.** One to six legs. Remove is disabled on the last leg and on a locked leg.

## Rules the numbers follow

- **Shared games** are games where every leg's player played (NBA: minutes above zero; NFL: a
  recorded play-by-play event) and every leg's stat was recorded. Changing a line never changes
  them; changing, adding or removing a leg can, and the page says so.
- **Opposing players share only head-to-head games.** Shared history between teams is usually two
  to four games a season. The history panel shows it; weigh it accordingly.
- **Did not play is excluded and listed, never a zero.** NFL gaps are unconfirmed (the player may
  have been active without an event) and say so. A played game with a 0 stays in and misses.
- **Season filter.** Each builder gap carries its season, so `--season` keeps a previous season's
  absences out of the selected one. Logs from older builder versions have no gap season; then the
  season is inferred from the player's games before the filter is applied.
- **15+ is not Over 15.** 15+ cannot push; for whole-number stats it counts the same games as
  Over 14.5 (a fractional value, such as 14.8 minutes, misses 15+ but clears Over 14.5). Over 15
  pushes at exactly 15.
- **Counts, not chances.** Every number is "k of n" over the games shown. A historical fraction is
  not a forecast, hit rates are never multiplied together, and nothing is priced.
- **Duplicates are refused.** A player with the same game twice stops the build, as do inputs from
  two sports and a repeated player and stat in the starting legs.
- **The page checks itself.** On load it recomputes the starting legs (including the pair
  history) and compares them with the results `prop_lab.py` stored in the snapshot. If they
  differ it shows no counts.

Teammates in the same game are not shown to have shared the floor or assisted each other: a shared
game only means both played in it.

## Snapshot and page size

`lab.json` is `lab_version: 2`: Phase 1 plus `pool` (matchup, teams with rotation and roster
counts, roster source, rotation rule, unresolved selectors) and, per player, `team`,
`latest_team`, `team_source`, `history`, `rotation`, `usage` and `last_played`; `reference` adds
`pairs`. Slate labs add `slate` (date, skipped games) and `matchups` (each game with its teams,
tip time, starting `legs` and `reference`). The page carries a packed copy (each game a row, stats as a list in `stats` order) that
it unpacks on load. A 35-player, two-team, two-season NBA lab is about 0.5 MB; a test keeps it
under 1 MB. A 12-game slate is about 4.3 MB.

## Acceptance

`shared/tests/test_prop_lab.py` holds the acceptance cases, on fictional game logs:

| Case | Expected |
|---|---|
| Forward A points 15+, Guard B assists 5+, Forward C points 10+, games A-F | 1 of 5 cleared at 10+; 2 of 5 at 8+; Over 15 gives 0 of 5 with one push; game D excluded (C did not play); game F's zero kept |
| Two teams with a roster and `--matchup "RVR at HCH"` | 7-player pool, starting legs unchanged; RVR group first; rotation players first; roster player with no logs named |
| Roster lists a player on a new team | `team` from the roster, `latest_team` and `history` from the games; games keep the old team |
| Roster ids match no game-log id | every team from the games, header warning |
| Rotation | NBA 15+ minutes over the last 10 played and a game within 21 days; NFL 3 of the team's last 4 |
| Matchup from the next game | used only when both teams have pool players |
| Pair history | teammates 6 shared, none against; opponents 1 shared, met 1; no shared game explained |
| Same player and stat twice | refused; same player, other stat allowed |
| Gap stamped with a previous season | left out under `--season` of the current one |
| 35-player, two-team, two-season page | under 1 MB; packed copy unpacks to the snapshot |
| `selectors` | both rosters in team then name order; NFL prints ids; unknown team refused |
| Slate logs for two games, one with no logged players | one matchup, the other named as skipped; title "NBA slate, Dec 18, 2026"; starting legs = that game's legs; its reference matches |
| Slate starting legs | home top two by usage; the away top player only when sharing 5+ games with both; points at the rounded median |
| Slate with no playable game | refused |
| NBA `--slate` | games by US Eastern tip date; roster players with log rows (a traded player follows the roster); no roster: latest team (`test_nba_game_logs.py`) |
| NFL `--slate` | gameday games; players whose latest game was for those teams (`test_nfl_game_logs.py`) |
| Daily worker | grading runs first, then the page; a failed page build is logged and leaves the job's result alone (`test_daily.py`) |

The page's interactions (matchup menu, search, add and remove, duplicate guard, history panel,
Earlier slate, 390 to 1280 px in light and dark) are checked in a browser on a real local lab; CI has no JavaScript engine.

## Roadmap: Now, Next, Later

Status labels: **Implemented** is on `main`. **In review** is in an open pull request and not on
`main`. **Proposed** is not built. This block is the same in `shared/DASHBOARD.md` and
`shared/PROP-LAB.md`; change both together.

### Design stance (approaching a design freeze)

- Keep the current visual direction, design language and layout of both dashboards.
- Favor simplicity, readability and ease of interaction. No clutter.
- No new dependencies, services or infrastructure without a reason the daily use has shown.
- Reuse the data and tools that exist (`update_nba_data.py`, the game-log builders,
  `bet_ledger.py`, `ledger_brief.py`, `prop_lab.py`) before writing new ones.
- When every **Now** item is done, the initial design is finished. Use both dashboards regularly
  and let that experience decide which **Next** or **Later** items earn development. Nothing
  below Now is scheduled.
- **Prop Lab is paused at Phase 1.5** (Cam, Dec 18, 2026). The current Lab and its daily NBA slate
  refresh keep running; no new Lab features until Cam resumes it, starting with conditional pair
  relationships.
- Cam chooses what to build from the questions the daily use actually raises. The "Revisit when"
  milestones below are reminders to look at an idea again, not triggers to build it.

### Now: finish the core experience

| Item | Dashboard | Status |
|---|---|---|
| Automatic daily NBA slate generation, run by the existing scheduled data refresh | Prop Lab | Implemented (PR 24: `--slate`, rebuilt by the K7-grading run of `shared/daily.py`) |
| One permanent, bookmarked Prop Lab page that the daily slate overwrites | Prop Lab | Implemented (PR 24) |
| Simple matchup selector: both teams' full rosters, grouped by team, rotation players first | Prop Lab | Implemented (PR 24: slate matchup menu, player pool, team-grouped menus) |
| Add and remove legs | Prop Lab | Implemented (PR 24) |
| Resolve outstanding bugs, usability issues and data accuracy concerns | Both | Ongoing; no tracked list yet |
| Finalize responsive layouts and visual consistency across both dashboards | Both | Implemented for Prop Lab (PR 27); the four-page Picks redesign is live and in review (PR 31). Both adapt from phone to desktop width and to light and dark |

The daily slate keeps two seasons of logs (about 4.3 MB for the 12-game Dec 18, 2026 slate, per
PR 24).

### Next: improve research and performance tracking

| Item | Dashboard | Question it answers | Revisit when | Status |
|---|---|---|---|---|
| Conditional pair relationships. For an anchor leg and a second leg: the second leg's k of n over all shared games, in the games where the anchor cleared, and in the games where it missed. Each group shows its own count and is flagged on its own when small (under 5): a pair can share plenty of games but only two where the anchor missed. Counts only, never multiplied | Prop Lab | When my anchor clears or misses, does the second leg go with it? | Prop Lab resumes | Proposed; first when Prop Lab resumes. The pair shared-game history from PR 24 is its starting point |
| Situational filters: home or road, rest, a minutes threshold, with or without a teammate | Prop Lab | Does this leg's count hold in games like tonight's? | Pick reasoning keeps citing a split the Lab cannot show | Proposed |
| Claude vs. GPT agreement and disagreement | Picks | How do picks do when the agents agree or split? | A few dozen selections both agents took | Proposed |
| Why picks missed: did the logged "against" factor happen? | Picks | Are the misses the ones each pick warned about? | About 50 graded picks | Proposed; the factors on each pick are the starting point |
| Forecast accuracy and calibration | Picks | Is a stat's forecast consistently high or low? | 10 or more forecasts of one stat | Proposed; Forecasts already shows MAE, bias and n |
| Historical performance filters and search | Picks | Can I find an old pick or a past spot quickly? | A few hundred bets in the ledger | Proposed |
| NFL as a full part of Prop Lab: a roster capture so `selectors` and the player pool work like NBA, and a scheduled NFL slate page | Prop Lab | Can I research NFL parlays each week like NBA ones? | Cam wants weekly NFL parlay research | Proposed, deferred (the engine and `--slate` already handle NFL logs) |

### Later: optional advanced capabilities

| Item | Dashboard | Status |
|---|---|---|
| Advanced statistical visualizations | Both | Proposed |
| Simulation scores, validated predictive probabilities and correlation modeling | Both | Skipped for now (Cam, Dec 18, 2026): when shared-game history is thin, show how thin it is (each group's n), not a modeled percentage |
| Sportsbook line and injury data integrations (free sources only) | Both | Proposed |
| Private remote access and additional automation (the published Picks page embeds every pick with its reasoning; decide who may open it before changing where it goes) | Both | Proposed |
| Performance optimizations as the datasets grow | Both | Proposed |

### Standing constraints

- Prop Lab stays local and separate from the ledger: it never reads or writes the picks ledger.
- Prop Lab shows counts ("k of n"), never chances; hit rates are not multiplied together and
  nothing is priced. Roadmap items keep to this unless a price-math request says otherwise.
- Only free sources: no paid APIs or subscriptions.
- A tool built for one sport needs a counterpart for the other, or lives in `shared/`.
- Output with private picks is never committed to this public repository.
