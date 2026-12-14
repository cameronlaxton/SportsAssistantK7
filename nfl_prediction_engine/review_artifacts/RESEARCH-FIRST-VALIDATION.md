# Research-first change validation — October 11, 2026

Implemented in betting-kb, using its own code and instructions.

## Resulting behavior

- Analyst recommendations, leans, watchlist ideas and avoids remain independent of model
  BET/PASS/DIAGNOSTIC/ERROR outcomes. No numerical eligibility gate hides research candidates.
- Recent results, observed threshold hits, comparable roles, opportunities, zero games and
  missing observations are shown explicitly. Historical hit rates never become forecasts.
- Main and alternate offers are retained, including one-sided prices that cannot be devigged.
- The old eight-point disagreement veto is an evidence-backed review threshold. A reviewed
  candidate still needs the existing freshness, settlement, anchor and value checks for the
  specific model-qualified BET label. The default -110/-110 configuration is now feasible.
- Exact eight-point comparisons tolerate floating-point rounding. Break-even price references
  refund pushes and require re-evaluation when a new quote changes the market inputs.
- Root AGENTS.md and the canonical KBA 11 block make this workflow explicit for future agents.

## Verification

- Complete NFL suite: **382 passed**.
- Freshness inventory suite: **5 passed**, using the bundled runtime's IANA timezone data.
- End-to-end JSON board -> JSON records and readable Markdown: successful.
- Regression examples include analyst recommendations preserved through model PASS,
  DIAGNOSTIC, ERROR and absent-model outcomes; no minimum-sample research gate; no
  missing-as-zero conversion or window backfilling; inactive/future exclusions; duplicate
  rejection; exact-line push handling; reviewed-gap eligibility; and source-file protection.

The entirely fictional example board produces:

| Candidate | Analyst view | Separate model results |
|---|---|---|
| Example reception prop | Recommend, with conditions | Alternate retained without an opposite price; main-line PASS |
| Example passing-yard prop | Lean | BET after documented large-gap review |

Example input: `examples/prop_research.synthetic.json`.
SHA-256: `0271f37f43b68226b7a6ab09edb81879f6432617fcb645abf48db63e9cb2a73a`.

Readable output: `prop_research.synthetic.preview.md`.
Full provenance and evaluator records: `prop_research.synthetic.result.json`.
These fixtures verify program behavior, not live recommendations or future betting accuracy.
Outcome-based calibration and actual-price performance require later recorded outcomes.

Recovery copies of the original evaluator and principal guidance are under
`_archive/research-first-2026-10-11/`. Source statistical profiles were not edited.
