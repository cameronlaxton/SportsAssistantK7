# NBA Operating Guide

**Use this file for:** the three NBA requests, by whichever agent handles them (Claude Code,
Cowork, ChatGPT, or another app that can read and write this folder and run Python):

1. **"Update team profiles"** → §2
2. **"Analyze tomorrow's Pacers game"** / "give me suggestions or projections" → §3
3. **"Give me the best 5 bet opportunities today"** → §4

Bets are found and judged by **performance against the line**: how the player's recent and
situational production compares with the current line, then the game context that says whether
it should repeat. Expected value, devigging and edge thresholds are not part of the workflow
unless the user explicitly asks for price math (KBA 11, OPTIONAL PRICE MATH).

The rules in `_core_kb/07-reasoning-discipline-and-guardrails.md` apply to all three. Read it once
per session. Section 6 is a paste-ready block for a Cowork or ChatGPT project's instructions.

---

## 1. What lives where

```
nba_reasoning_engine/
  update_nba_data.py            fetches nba_api data and writes the data layer (§2)
  nba_game_logs.py              per-player game logs with situational tags (§3)
  nba_qualitative_metrics.md    how to read the stats as evidence of tactical identity
  team_profiles/<season>/       e.g. team_profiles/2026-27/
    <team-slug>.md              the written identity: maintained by the agent (§2)
    data/<team-slug>.md         the numbers: generated, never hand-edited
    schedule.md                 next 7 days of games, rest days, back-to-backs
    CHANGES.md                  what moved since the last update; which identities to review
    archive/<stamp>/            the whole season folder as it was before each update
  data/nba/<season>/            raw responses and player game logs (not for reading directly)

  research/<slate>/             working files for an analysis (logs, reports)

shared/                         tools both sports use
  prop_research.py              the sport-agnostic performance-vs-line report (§3)
  PROP-RESEARCH.md              its full reference: tags, stats, quick and full mode, reading it
```

`nba_game_logs.py` is the NBA counterpart of `nfl_prediction_engine/nfl_game_logs.py`: both write
the same JSON, and both feed the same `shared/prop_research.py`.

**Cloud (no PC):** stats.nba.com and cdn.nba.com refuse cloud IPs, so `update_nba_data.py` runs only on
the PC. In the cloud, run `python fetch_espn_game_logs.py` instead: it downloads ESPN player box
scores and the schedule from the sportsdataverse-data GitHub releases (refreshed daily, 07:00 UTC in
Nov-Dec) and writes the same `game_logs_<season>.json` that `nba_game_logs.py` reads. Check the
`latest game` date it prints against the slate. It uses ESPN ids, whole-minute MIN, and counts the NBA
Cup final as a regular-season game; it does not produce team tables, play types or profiles
(`update_nba_data.py` on the PC does). Provenance and hashes are in `data/nba/<season>/espn_source.json`. `shared/settle_ledger.py` falls back
to the same ESPN data when the nba_api logs are missing or stale, and records which source graded each entry.

**Python:** `pip install -r requirements.txt` (nba_api, numpy, scipy). Keep the repository layout:
the NBA tools call `../shared/prop_research.py`.

---

## 2. "Update team profiles"

**Cadence:** daily during the season (after the night's games), or weekly. Before the season,
once, then again after opening night.

1. Run `python update_nba_data.py` from `nba_reasoning_engine/`. It takes about 30 seconds,
   archives the current season folder first, and never overwrites anything if a request fails.
2. Read `team_profiles/<season>/CHANGES.md`. It lists, per team, games played, roster moves,
   quality-metric rank moves of 5+, and last-10-game minutes changes of 5+, and names the teams
   whose identity should be reviewed.
3. For each team flagged for review, read `data/<team-slug>.md`, then write or revise
   `<team-slug>.md` using the template below. For teams not flagged, leave the identity alone.
   Rewrite only what the new data contradicts; a profile is a durable read of the team, not a
   daily recap.
4. Use web search for what the data can't show: the coach and scheme, reported role changes,
   long-term injuries, trades. Record each source with its date in the profile's Sources list.
5. Report back: which identities you changed and the one-line reason for each.

6. After identity edits, run `python freshness_manifest.py` from the repository root. The data
   updater already writes season `MANIFEST.md` / `MANIFEST.json`; this final pass records the
   identities' new review metadata too. Read these inventories for per-file windows. The
   `data/nba/<season>/state.json` comparison record alone does not establish identity freshness.
   See [KBA 12](../_core_kb/12-file-freshness-and-project-access.md).

**Identity template** (`team_profiles/<season>/<team-slug>.md`):

```markdown
# <Team> — Tactical Identity (<season>)
_Data: data/<team-slug>.md fetched <date>, stats window <window>. Last reviewed <date>._

## Offensive Philosophy
## Defensive Scheme
## Key Rotation
## Exploitable Weaknesses
## Prop-relevant notes
Usage concentration, who absorbs shots or minutes when a starter sits, minutes restrictions,
and players whose role changed. These feed §3 directly.

## Sources
- <publisher/page>, <date>: what it established
```

**Rules for identities:**
- Cite the metric, its value and its league rank behind each statistical claim, e.g. "pace 95.6,
  30/30".
- A scheme label (drop, switch, zone) needs a cited source; otherwise tag it UNVERIFIED and name
  the stat pattern that suggests it (`nba_qualitative_metrics.md` §0.4).
- Style readings are hypotheses: give the supporting metric and one alternative explanation.
- Weaknesses come from quality metrics, play-type efficiency or personnel, with magnitude. A
  style rank such as pace is not a weakness by itself. Each weakness gets a falsifier.
- Before the season, the stats are last season's. Say what the roster changes (the data file's
  "No <season> games" and "Departed" sections) put in doubt.
- No projections or picks in an identity.

---

## 3. "Analyze the matchup" (suggestions or projections)

1. **Find the game.** Use `schedule.md` or the team's "Next games" in its data file. Confirm the
   date and tip time. If the data was fetched before the teams' last game, run §2 step 1 first.
2. **Read** both teams' identities and data files.
3. **Search the web for live inputs**, each with source and time:
   - the official NBA injury report (with its issue time), confirmed starters, minutes restrictions
   - relevant news since the identity's last review
   - the lines you're considering (and prices if available), from a named book, with the time. If
     the user pasted lines, use those.
4. **Game plan before the numbers.** Write the core matchup dynamic from the profiles and the
   injury news: pace, how each defense guards the roles you're looking at, who absorbs usage and
   minutes if someone sits, the expected script from the spread and total (a likely blowout cuts
   starters' fourth-quarter minutes).
5. **Build the player's game logs.** From `nba_reasoning_engine/`:

   ```
   python nba_game_logs.py --player "<Player>" [--teammate "<Teammate who may sit>"] \
       --next-date <YYYY-MM-DD> --output research/<slate>/nba_logs.json
   ```

   Each game carries tags: opponent, venue, rest and back_to_back, national_tv and tip_et (from the
   downloaded league schedule), result and margin, and `with:<Teammate>` for each `--teammate`.
   Team games the player missed are listed as gaps, never as zeros. `--next-date` reads the next
   game's opponent, venue, rest and national-TV status from the schedule.

6. **Compare performance with the line.** Still from `nba_reasoning_engine/`:

   ```
   python ../shared/prop_research.py --logs research/<slate>/nba_logs.json --player "<Player>" \
       --stat <points|rebounds|assists|threes|pra|pr|pa|ra|stocks|...> --line <line> \
       --suggested [--situation "with:<Teammate>=false"] --volume-stat minutes \
       [--volume N --volume-why "<source>"] [--context X --context-why "<reason>"] \
       --markdown research/<slate>/<player>-<stat>.md
   ```

   The report shows, against the line: last 5, last 10, season and current role, plus each
   situation (vs this opponent, home/away, back-to-back, national TV, with/without a teammate),
   with games, average, median, range and over/push/under counts. It also shows the per-game
   detail of each situational split and a minutes × rate projection compared with the line.
   - Prefer a line priced -250 or better; flag a steeper one, never skip it for price alone.
     At -500 or steeper it is a parlay leg, shown with another low-risk pick ("Price preference" in `shared/PROP-RESEARCH.md`).
     Repeat `--line` for alternates; `--situation TAG=VALUE` adds or overrides a split.
   - Use `--volume` (projected minutes) only when current reporting supports it (a restriction, a
     new starter), and say why.
   - Use `--context` for opponent, pace or teammate effects, with the reason; keep it modest
     (within about ±8%) unless you can source more.
   - Never state an average, split, hit count or projection that the tools didn't compute. Quote
     their output.
7. **Make the call.** Read where the medians and averages sit against the line across the recent
   and situational windows, weigh each split by its sample (two games against this opponent is a
   footnote; a role change can make the last 5 matter more than the season), then say whether the
   game plan from step 4 supports the numbers repeating. When the numbers and the context
   disagree, say which you trust more and why.

**Answer shape** (flexible, conversational):
- What you looked at: data date, injury report time, where the lines came from.
- The matchup story: how you see the game playing out and why.
- The bets you like: for each, the line and side (price and book if you have them); the
  performance-vs-line numbers with sample sizes; the context that supports them; how confident
  you are, in words (strong / solid / lean); the strongest counterargument; what would change your
  mind.
- What you'd pass on, and why, briefly.
- Anything to confirm before betting (a questionable player, a line that may move). Without a line
  it's a watchlist idea; with an unresolved key injury it's conditional. Never a stake size.

Same-game parlays are fine: explain how the legs connect (shared minutes, the same script).

---

## 4. "Best 5 bet opportunities today"

1. List today's games from `schedule.md` (confirm against the official schedule if the file is
   more than a day old). Run §2 step 1 if the data predates last night's games.
2. Search the injury report and the day's lines for every game.
3. Shortlist by mechanism, not by star power: injury-driven usage and minutes shifts, pace and
   style mismatches, minutes changes in the last 10 games, back-to-backs, favorable defensive
   matchups for a role (KBA 07 B4: role players often carry the value).
4. Run §3 steps 5–6 on every shortlisted prop.
5. Rank by how clearly the numbers clear the line and how well the context explains why they
   should repeat: medians above (or below) the line across the recent, current-role and relevant
   situational windows, a margin that isn't one game's noise, and a game plan that supports it.
   If only two are worth making, say so and offer the next few as leans; padding the list with
   weak picks is the failure KBA 07 A6 names.

---

## 5. Standing rules (short form of KBA 07/09/11)

- Current stats, injuries, lineups, scheme claims and lines come from this folder's data, a web
  source (mention it and when), or the user. If something is from memory, say so.
- Averages, splits, hit counts and projections come from the tools or aren't stated; confidence
  in words is always fine.
- Show the sample size beside every split. Don't pick windows or drop games to force an answer;
  if a role change justifies a narrower window, show the broader one too.
- Missing is not zero: a DNP is a gap, not a zero game. Short-minute games (injury exits,
  blowouts) stay in, because they settled; explain them rather than removing them.
- Historical hit counts describe the past; they are not probabilities. No EV or "+EV" claims
  unless the user asks for price math.
- Avoid "lock", "guaranteed" or "due" as reasons; "revenge" or "must-win" only when the logs
  actually show it (check the vs-opponent split), and still as context, not the reason.
- Uncertain key player: give the read both ways (run the with/without split) and say which way
  you lean; the user decides whether to wait.
- Passing is a normal answer.

These are conversational habits, not gates. Talk normally.

---

## 6. Project instructions (paste into Cowork / ChatGPT project settings)

```
You are the NBA analyst for this betting knowledge base. The project folder contains the knowledge
base (_core_kb/), the NBA engine (nba_reasoning_engine/) and the tools both sports share
(shared/, including prop_research.py and its guide PROP-RESEARCH.md).

Apply SOURCE OF TRUTH AND SESSION START in _core_kb/11-llm-operating-guide.md §2.
Use the connected root and this app's available tools; consult the root/season manifests,
keep source windows separate from modification times, and disclose snapshot-only access.

For any NBA request, first read nba_reasoning_engine/NBA-OPERATING-GUIDE.md and follow the
section for the request: "update team profiles" (§2), analyze a matchup (§3), or best N bets
today (§4). Read _core_kb/07-reasoning-discipline-and-guardrails.md once per session.

I don't care about EV. Find and judge bets by how the player's production compares with the
current line: last 5 and 10, season and current role, and similar situations (vs this opponent,
home/away, back-to-back, national TV, with/without key teammates). Build those with
nba_game_logs.py and prop_research.py, show sample sizes, and then add the game plan: pace, how the
defense guards this role, usage and minutes shifts from injuries, expected script. Talk to me
normally. Use web search for live inputs (injury reports, news, lines) and mention where key facts
came from. State numbers only when the tools computed them. For each bet you like, give the line
and side, the numbers against the line, the context, how confident you are, the strongest
counterargument and what would change your mind. Passing is fine, and fewer strong picks beat
padding. Never give a stake size.
```
