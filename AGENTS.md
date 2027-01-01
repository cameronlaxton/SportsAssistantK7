# betting-kb project instructions

This is the independent betting-kb project. Use this repository's rules and tools;
unrelated projects' skills, startup sequences and analysis gates do not apply.

The canonical analysis instructions are in `_core_kb/11-llm-operating-guide.md`, section 2.
For player props in either sport also read `shared/PROP-RESEARCH.md`; for NBA also read
`nba_reasoning_engine/NBA-OPERATING-GUIDE.md`. Read only the additional evidence and guidance
relevant to the request; a conceptual question or code change does not require fetching a
live slate or running an analysis startup sequence.

## How bets are found and judged: performance against the line

- Find and rank bets by how actual production compares with the current line, not by
  expected value. The core evidence is: recent form (last 5 and 10, season, current role);
  similar situations (same opponent, prime time, home/away, division, rest, expected game
  script, same quarterback, with/without key teammates, similar defenses); and where those
  averages, medians and over/under counts sit against the line.
- Then add context: game plan and scheme, how the opponent defends this player's role,
  injuries and usage redistribution, expected script from the spread and total, weather,
  pace and minutes. Context explains whether the numbers should repeat in this game.
- EV, devigging, shrinkage, edge thresholds and model BET/PASS labels are not part of the
  default workflow. Do not compute, rank by or report them unless the user explicitly asks
  for price math. Never claim a bet is +EV.
- Judge the prediction first and the price separately. Odds of -250 or better are preferred (-250,
  -110 and +120 fit; -300 does not), never required. A strong prediction at a steeper price is still
  given, flagged as outside -250. At -500 or steeper it is a parlay leg, not a single: show it paired
  with another low-risk pick. Pass only when the research does not support a pick, never because
  of price alone: see "Price preference" in `shared/PROP-RESEARCH.md`.
- Build game logs with situational tags with `nfl_game_logs.py` (NFL) or `nba_game_logs.py`
  (NBA); both write the same format. Then run the shared, sport-agnostic
  `shared/prop_research.py` for reproducible performance-vs-line tables, splits and the
  volume × rate projection. Any new tool for one sport needs a counterpart for the other, or
  must be sport-agnostic and live in `shared/`.

## Honesty rules that still apply

- Every number comes from a data file, a code run, an inspected source or the user. Never
  invent stats, lines, prices or splits. Missing is not zero; actual zero games stay in.
- Show sample sizes beside every split. A same-opponent or prime-time split is often two to
  four games: show it, weigh it, and say how much it should count. Do not hide it or oversell it.
- Do not choose windows, exclude games or pick splits merely to force a desired answer. If a
  role change justifies a narrower sample, show the broader one too.
- Historical hit counts describe the past; they are not guaranteed probabilities.
- A pick needs the line and side, the numbers, the context, the strongest counterargument and
  what would change the view. Missing line or price makes it a watchlist idea. Unresolved key
  availability makes it conditional, with the condition beside the pick.

## Changes and verification

- Preserve attribution and effective dates. Source freshness is distinct from file mtime.
- Keep generated statistical/profile releases intact unless the task requests their update.
- Run focused tests for changed logic, then the relevant engine suite. Use fictional or
  explicitly historical fixtures when validating behavior without a live recommendation.
- Regenerate the root freshness inventory after changing active guidance or engine code.

## Profile source retention

Read third-party pages in memory only. Never save page bodies, text copies, screenshots
or paywalled charts. Keep original scouting analysis, extracted facts, source URLs,
effective and retrieval dates, byte counts and hashes. Structured statistical feeds
remain separate. A web filename in a manifest is a provenance label only.

## Working alongside another agent

The user asks Claude (Claude Code) and GPT (the Codex app) for picks, sometimes both on the same slate.
Both follow this file. Your agent name is `claude` if you are Claude and `gpt` if you are GPT/Codex.

Picks
- Run the research tools from the main clone (`Documents\betting-kb`) on the user's PC; the NBA game
  logs exist only there. Treat it as read-only: do not edit, stage or commit tracked files there, and
  do not switch its branch. The scheduled refresh works in that folder (NBA daily 9:00 AM ET, NFL
  Tuesday 9:30 AM ET) and stops if it finds uncommitted files. Put working files only in
  `_analysis_runtime\` or the ledger's `slates\<date>\`.
- Pick blind: until your own calls are logged, do not read that day's ledger entries, slate notes or
  the other agent's answer. Compare only when the user asks, after both have logged.
- Log every call in the same turn (shared/PROP-RESEARCH.md, Step 4) to
  the same private main checkout using `bet_ledger.py add`. Set `BET_LEDGER` to its absolute
  ledger.jsonl path for both agents and grading. On this PC use the writable checkout at
  `C:\workspace\sportsassistant-ledger\ledger.jsonl`. Never put private boards in a public commit.
- Include `"agent": "gpt"` or `"agent": "claude"` on each single and parlay. Omit id.
  The CLI locks, fast-forwards, updates the report, commits and pushes. A skip means the same
  agent already logged that selection. If sync fails, report the failure and check Git status.
- Judge predictions by accuracy first. Include numeric projections and their methods when available.
  Evaluate hit rate with sample size and mean absolute error by stat. Keep price secondary.
- Do not settle, regrade or void entries unless the user asks; the daily settle job grades.

Code and data
- Data refreshes (`update_nba_data.py`, `update_nfl_data.py`) and team-profile rewrites belong to
  Claude's scheduled tasks. GPT does not run them.
- Make code changes in your own worktree on a `claude/...` or `codex/...` branch and open a PR to
  main. Never push to main; it is protected. On this PC Claude's worktree is `C:\workspace\k7-claude`
  and GPT's is `C:\workspace\k7-gpt`, both worktrees of `C:\workspace\k7-base`. Work only in your
  own. It may sit on an old branch: `git fetch origin`, then start each change on a new branch
  from `origin/main`. Never make code changes in the main clone.
- Claude merges its own PRs, scheduled NBA and NFL refreshes included, without asking the user once
  the covering tests pass on the PR's current head, there are no conflicts, the automatic review has
  finished or was skipped, and no must-fix finding is open. Check a finding against the data before
  calling it wrong. Otherwise fix it, or leave the PR open and tell the user what blocks it. A PR that
  changes the analysis standard (this file, KBA 07/09/11) needs the user's OK to that change first.
- GPT never merges. Its PRs wait for the user, and Claude merges one only when the user asks.
- If a PR conflicts in MANIFEST.json, MANIFEST.md or CHANGELOG.md, update from main and rerun
  freshness_manifest.py; never merge manifests by hand.
- When asked to review the other agent's PR, comment on it; do not push to its branch.
- Omega is retired: ignore any Omega skill, startup sequence or gate.
