# Prop Lab: several legs against chosen lines, in the games they shared

Prop Lab is a local research page. It takes two to six player legs (one also works), finds the
past games where every leg's player played, and shows how often each leg, and all of them
together, cleared the lines you set. Change a line, lock a leg or flip a leg between N+, over and
under, and the page names the games that change result. It works for NBA and NFL alike.

It is a companion to `prop_research.py`, not a replacement: one leg's full performance-vs-line
report (windows, situations, projection) still comes from `prop_research.py`.

| Piece | File |
|---|---|
| Engine and command line | `shared/prop_lab.py` |
| Page (filled with the snapshot) | `shared/prop_lab_template.html`; ship the two together |
| Tests | `shared/tests/test_prop_lab.py`, plus a builder hand-off test in each engine's `test_*_game_logs.py` |

## Build a lab

1. Build tagged game logs for the players with the sport's builder (`PROP-RESEARCH.md`, Step 2).
   Write them under `_analysis_runtime/prop-lab/<date>-<name>/`, which Git ignores.
2. Build the lab into the same folder:

   ```
   python shared/prop_lab.py build --logs _analysis_runtime/prop-lab/<date>-<name>/logs.json \
       --leg "Pascal Siakam:points:20+" --leg "Tyrese Haliburton:assists:o8.5" \
       --leg "Siakam:rebounds:u7.5" --title "IND at BOS" \
       --out _analysis_runtime/prop-lab/<date>-<name>
   ```

3. Open `prop-lab.html` in a browser. `lab.json` beside it is the snapshot the page was built from.

`--leg` is `PLAYER:STAT:LINE`. PLAYER is the builder selector, the name (a unique part is
enough) or the player id. STAT is any stat the builder wrote (`points`, `pra`, `receptions`,
`receiving_yards` ...). LINE is `N+` (at least N), `oX` (over X) or `uX` (under X). Repeat
`--logs` for several builder runs of one sport, and `--season` to keep only some seasons. A player
with no games left after `--season` is left out of the lab and named in the header.

The command refuses to write inside a Git working tree unless Git ignores both files it writes
there, so labs do not end up in commits. It never reads or writes the picks ledger and logs nothing.

## What the page shows

- **Header:** source, seasons, the last completed game, when the logs were retrieved and when the
  lab was built. A chip says **Current**, **Stale input** (logs older than 36 hours for NBA or 8
  days for NFL when the lab was built) or **Unavailable**. With several `--logs` inputs the oldest
  one decides: one fresh batch cannot make a stale one look current, and an input with no
  retrieval time makes the lab stale.
- **Tiles:** of the games shown, how many cleared every leg, missed one leg, or missed two or more.
  Games where a leg pushed and none missed are counted apart.
- **Window:** the latest 5, the latest 10 or all shared games.
- **Leg cards:** player, stat, line type and line; a lock; one bar per game against the line; the
  leg's count in the shared games and over all the player's own games; mean and median.
- **Alternate lines:** five nearby lines for one leg, each with the games where every leg cleared
  and the games where that leg alone cleared.
- **Original vs current:** the games gained and lost against the starting lines, the last change,
  and the legs that alone blocked a game.
- **Game log:** every shared game, newest first, with each leg's value and result, and the excluded
  games with their reasons.

## Rules the numbers follow

- **Shared games** are games where every leg's player played (NBA: minutes above zero; NFL: a
  recorded play-by-play event) and every leg's stat was recorded. Changing a line never changes
  them; changing a player or stat can, and the page says so.
- **Did not play is excluded and listed, never a zero.** NFL gaps are unconfirmed (the player may
  have been active without an event) and say so. A played game with a 0 stays in and misses.
- **15+ is not Over 15.** 15+ cannot push; for whole-number stats it counts the same games as
  Over 14.5 (a fractional value, such as 14.8 minutes, misses 15+ but clears Over 14.5). Over 15
  pushes at exactly 15.
- **Counts, not chances.** Every number is "k of n" over the games shown. A historical fraction is
  not a forecast, hit rates are never multiplied together, and nothing is priced.
- **Duplicates are refused.** A player with the same game twice stops the build, as do inputs from
  two sports.
- **The page checks itself.** On load it recomputes the starting legs and compares them with the
  results `prop_lab.py` stored in the snapshot. If they differ it shows no counts.

Teammates in the same game are not shown to have shared the floor or assisted each other: a shared
game only means both played in it.
