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
