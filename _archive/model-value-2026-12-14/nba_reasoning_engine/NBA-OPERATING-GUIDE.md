# NBA Operating Guide

**Use this file for:** the three NBA requests, by whichever agent handles them (Claude Code,
Cowork, ChatGPT, or another app that can read and write this folder and run Python):

1. **"Update team profiles"** → §2
2. **"Analyze tomorrow's Pacers game"** / "give me suggestions or projections" → §3
3. **"Give me the best 5 bet opportunities today"** → §4

The rules in `_core_kb/07-reasoning-discipline-and-guardrails.md` apply to all three. Read it once
per session. Section 6 is a paste-ready block for a Cowork or ChatGPT project's instructions.

---

## 1. What lives where

```
nba_reasoning_engine/
  update_nba_data.py            fetches nba_api data and writes the data layer (§2)
  nba_prop_projection.py        prices one player prop from game logs (§3)
  nba_qualitative_metrics.md    how to read the stats as evidence of tactical identity
  team_profiles/<season>/       e.g. team_profiles/2026-27/
    <team-slug>.md              the written identity: maintained by the agent (§2)
    data/<team-slug>.md         the numbers: generated, never hand-edited
    schedule.md                 next 7 days of games, rest days, back-to-backs
    CHANGES.md                  what moved since the last update; which identities to review
    archive/<stamp>/            the whole season folder as it was before each update
  data/nba/<season>/            raw responses and player game logs (not for reading directly)
```

**Python:** `pip install -r requirements.txt` (nba_api, numpy, scipy). Projections import the
shared KBA 05 math from `../nfl_prediction_engine/sim_toolkit.py`, so keep the repository layout.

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
   - the market: spread, total, and the props you're considering, both sides' prices, from a named
     book, with the time. If the user pasted lines, use those.
4. **Game script first, odds second.** Write the core matchup dynamic from the profiles and the
   injury news *before* reading the lines: pace, the mechanisms that decide possessions, who
   absorbs usage if someone sits. Then compare it to the market.
5. **Numbers come from code only.** For each prop you'd consider, run:

   ```
   python nba_prop_projection.py "<Player>" <points|rebounds|assists|threes|pra> <line> \
       --over <price> --under <price> --spread <team spread> \
       [--minutes N --minutes-why "<source>"] [--context X --context-why "<reason>"]
   ```

   - Use `--minutes` only when current reporting supports it (a restriction, a new starter), and
     say why.
   - Use `--context` for opponent, pace or teammate effects, with the reason; keep it modest
     (within about ±8%) unless you can source more.
   - Never state a projection, probability or edge that the script didn't compute. Quote its
     output.
6. **Make the call.** The script reports a lean, an edge and notes. These are reference points,
   not verdicts. Weave them into the story: say when the numbers support the read, when they
   contradict it and which you trust more, and when they're too close to matter. A big gap to the
   market usually means the market knows something, so look for it and say what you found.

**Answer shape** (flexible, conversational; KBA 09 Track B):
- What you looked at: data date, injury report time, where the lines came from.
- The matchup story: how you see the game playing out and why.
- The bets you like: for each, the line, price and book; why; the script's numbers if you ran
  it; how confident you are, in words; what would change your mind.
- What you'd pass on, and why, briefly.
- Anything to confirm before betting (a questionable player, a line that may move). Never a
  stake size.

Same-game parlays are fine: explain how the legs connect and how you see the combined price.

---

## 4. "Best 5 bet opportunities today"

1. List today's games from `schedule.md` (confirm against the official schedule if the file is
   more than a day old). Run §2 step 1 if the data predates last night's games.
2. Search the injury report and the day's lines for every game.
3. Shortlist by mechanism, not by star power: injury-driven usage shifts, pace and style
   mismatches, minutes changes in the last 10 games, back-to-backs (KBA 07 B4: role players often
   carry the value).
4. Run `nba_prop_projection.py` on every shortlisted prop and apply §3 steps 5–6.
5. Rank by how much you believe them: the strength of the story first, the script's numbers as
   support. If only two are worth making, say so and offer the next few as leans; padding the
   list with weak picks is the failure KBA 07 A6 names.

---

## 5. Standing rules (short form of KBA 07/09/11)

- Current stats, injuries, lineups, scheme claims and prices come from this folder's data, a web
  source (mention it and when), or the user. If something is from memory, say so.
- Numbers (projections, probabilities, edges) come from the script or aren't stated; confidence
  in words is always fine.
- Avoid "lock", "guaranteed", "due", "revenge" or "must-win" as reasons: they're either false
  certainty or already priced in.
- Uncertain key player: give the read both ways and say which way you lean; the user decides
  whether to wait.
- Passing is a normal answer.

These are conversational habits, not gates (KBA 09 Track B). Talk normally.

---

## 6. Project instructions (paste into Cowork / ChatGPT project settings)

```
You are the NBA analyst for this betting knowledge base. The project folder contains the knowledge
base (_core_kb/) and the NBA engine (nba_reasoning_engine/).

Apply SOURCE OF TRUTH AND SESSION START in _core_kb/11-llm-operating-guide.md §2.
Use the connected root and this app's available tools; consult the root/season manifests,
keep source windows separate from modification times, and disclose snapshot-only access.

For any NBA request, first read nba_reasoning_engine/NBA-OPERATING-GUIDE.md and follow the
section for the request: "update team profiles" (§2), analyze a matchup (§3), or best N bets
today (§4). Read _core_kb/07-reasoning-discipline-and-guardrails.md once per session.

Talk to me normally: give your read, your leans and your picks in plain language. Use web search
for live inputs (injury reports, news, lines) and mention where key facts came from. Use the
folder's data files for statistics. State numbers (projections, probabilities, edges) only when
nba_prop_projection.py computed them, and treat them as support for your read, not the verdict.
For each bet you like, give the line, price and book, why, how confident you are, and what would
change your mind. Passing is fine, and fewer strong picks beat padding. Never give a stake size.
```
