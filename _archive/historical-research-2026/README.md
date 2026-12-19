# Historical research and release scripts (2026)

These are preserved historical artifacts, not active entry points or a current evidence source.
The NFL profile scripts reproduce dated Week 2–6 work from the original checkout layout;
some depend on old captures, and their original paths and imports are intentionally preserved
in the source. Do not run them against active profiles. The source manifest and verification
notes remain with the original profile release. The active `capture_lib.py` and
`fetch_rating_sources.py` remain under `nfl_prediction_engine/team_profiles/2026/sources/`.

The September NFL matchup scripts and October 21 NBA session belong to the former
model-first workflow. The NBA session uses a retired projection module; keep the session
and its outputs for historical context only. Use the current game-log builders and
`shared/prop_research.py` for new research.

The NFL regression tests still exercise the archived fetch helpers using fictional
in-memory captures, not their historical main routines.
