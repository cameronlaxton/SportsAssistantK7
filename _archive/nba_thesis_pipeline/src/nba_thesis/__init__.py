"""NBA Matchup Thesis engine - Track B (qualitative, scheme-first) of betting-kb.

Pipeline: ingest -> profile -> assemble a closed-world matchup packet -> staged LLM
reasoning (game script, player plots, market reveal + angles, red team) -> deterministic
guardrails -> Matchup Brief. No projection models live here; see docs/ARCHITECTURE.md.
"""

__version__ = "0.1.0"
