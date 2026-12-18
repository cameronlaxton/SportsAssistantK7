# SportsAssistantK7

A knowledge base and tool set for researching NFL and NBA player props and game bets with an AI
assistant. Bets are found and judged by **performance against the line**: recent form, similar
situations (same opponent, prime time or national TV, home/away, rest, script, with/without key
teammates) and where those numbers sit against the current line, followed by game-plan context.

- Start with [`AGENTS.md`](AGENTS.md) and [`_core_kb/00-README-INDEX.md`](_core_kb/00-README-INDEX.md).
- Assistant instructions: [`_core_kb/11-llm-operating-guide.md`](_core_kb/11-llm-operating-guide.md).
- Prop research for both sports: [`shared/PROP-RESEARCH.md`](shared/PROP-RESEARCH.md)
  (`nfl_game_logs.py` / `nba_game_logs.py` → `shared/prop_research.py`).

| Folder | Contents |
|---|---|
| `_core_kb/` | Sport-agnostic guidance: form and splits, context, guardrails, checklist, data sources, assistant instructions |
| `shared/` | Tools both sports use: `prop_research.py`, optional price tools, their tests and a fictional example |
| `nfl_prediction_engine/` | NFL only: nflverse capture updater (`update_nfl_data.py`), `nfl_game_logs.py`, team profiles, team ratings, NFL models |
| `nba_reasoning_engine/` | NBA only: data updater, `nba_game_logs.py`, team profiles, operating guide |
- NBA workflows: [`nba_reasoning_engine/NBA-OPERATING-GUIDE.md`](nba_reasoning_engine/NBA-OPERATING-GUIDE.md).

NBA raw data is not committed; run `python update_nba_data.py` in `nba_reasoning_engine/` (free
`nba_api`) to fetch it. Where nba_api is blocked (cloud sandboxes), `python fetch_espn_game_logs.py` loads game
logs and the schedule from the sportsdataverse-data GitHub releases instead. Historical hit counts describe the past; nothing here is a guarantee or
financial advice.
