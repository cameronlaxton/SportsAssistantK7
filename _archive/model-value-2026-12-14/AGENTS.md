# betting-kb project instructions

This is the independent betting-kb project. Use this repository's rules and tools;
unrelated projects' skills, startup sequences and analysis gates do not apply.

The canonical analysis instructions are in `_core_kb/11-llm-operating-guide.md`, section 2.
For NFL props also read `nfl_prediction_engine/NFL-PROP-RESEARCH.md`. Read only the
additional evidence and guidance relevant to the request; a conceptual question or code
change does not require fetching a live slate or running an analysis startup sequence.

## Research and recommendations

- Investigate plausible bets before filtering them by model value. The LLM may compare,
  challenge, rank and recommend supported ideas independently of the numerical evaluator.
- For NFL props, show recent production, opportunities, threshold counts and comparable
  roles. Use `prop_research.py` for reproducible summaries. Missing is not zero; actual
  zero games stay in the sample. Historical hit rates are not forecast probabilities.
- Report the analyst view and model-value verdict separately. Model PASS, DIAGNOSTIC,
  ERROR or not evaluated must not silently discard the candidate or rewrite the analyst view.
- A recommendation needs an intelligible case, counterargument and what would change the
  view. Missing primary facts produce conditions; missing prices produce watchlist ideas.
  Do not invent evidence, odds, forecasts or positive-EV claims to increase the pick count.
- Only `track_a_evaluator.evaluate()` grants the specific model-qualified BET label.
  A gap over eight percentage points requires an evidence-backed `DisagreementReview` for
  that label, not automatic rejection or user permission. Other model checks still apply.
- Do not choose shrink weights, thresholds, historical exclusions or sample windows merely
  to force a desired answer. Give actual sample sizes and preserve the strongest countercase.

## Changes and verification

- Preserve attribution and effective dates. Source freshness is distinct from file mtime.
- Keep generated statistical/profile releases intact unless the task requests their update.
- Run focused tests for changed logic, then the relevant engine suite. Use fictional or
  explicitly historical fixtures when validating behavior without a live recommendation.
- Regenerate the root freshness inventory after changing active guidance or engine code.
