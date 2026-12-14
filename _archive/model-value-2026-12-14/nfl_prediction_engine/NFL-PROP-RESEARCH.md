# NFL props: research first, price value separately

Use this workflow for matchup suggestions, player props and lines versus projections.
The analyst can investigate, compare and recommend supported ideas without a model-qualified
BET. A numerical PASS must not erase a promising candidate or become the entire answer.

## What the user should see

Lead with the analyst's strongest ideas and any conditions. For each, connect:

1. **Recent production:** actual game results, last five and ten appearances, season and a
   comparable current-role sample. Show threshold counts such as 3+, 4+ and 5+ receptions,
   or appropriate yardage and touchdown thresholds, with observed denominators.
2. **Repeatable opportunity:** targets, routes, attempts or carries; then catch rate,
   efficiency, quarterback, competing usage and expected game script. A supported role
   is enough to investigate a prop; a rare schematic mismatch is not required.
3. **Threshold and price:** main and useful alternate lines at actual books and prices.
   A lower threshold can hit more often while offering a worse price. Examine unders
   when the evidence supports them; do not assume every candidate should be an over.
4. **Analyst view:** recommend, lean, watch or avoid, with reason, strongest counterargument,
   a concrete falsifier and conditions. Give qualitative confidence without inventing a
   percentage. Rank by the strength of the full case and price, not just historical hits.
5. **Model value, if computed:** BET, PASS, DIAGNOSTIC or ERROR, alongside the analyst view.
   Explain disagreements. A recommendation based on judgment is allowed; label it honestly
   and do not claim the model established positive EV when it did not.

There is no mandatory candidate count, minimum sample or minimum historical hit rate for
research. Small samples lower confidence; missing inputs narrow the conclusion or create
conditions. Missing prices produce watchlist ideas. Never invent evidence to fill a quota.

## Historical support is not a probability forecast

Keep missing observations distinct from zero outcomes and inactive games. Last five means
the last five appearances, including an explicitly missing result; do not backfill older
known results to improve the denominator. Retain actual zero-production appearances.

Define comparable role explicitly, such as starting TE with the current quarterback and
personnel group, not simply TE. Do not silently omit disappointing games, injury exits or
bad opponents. If a changed regime justifies a separate sample, show the broader sample too.
Recent windows may cross seasons; list those seasons. Current-role and season windows in
the helper are restricted to the requested season.

Historical 20th/80th percentiles and the observed minimum are descriptive reference points.
The helper uses the lower observed order statistic at each percentile; the median is the
ordinary sample median. These are not guaranteed minimums or claims of an 80% next-game
chance. A future estimate needs a separately sourced opportunity/rate projection and a
distribution that accounts for zeros, dispersion and role uncertainty. Historical hit
rates alone never populate its probability.

An at-least threshold and a sportsbook over are different. 3+ receptions means X >= 3;
over 3 means X > 3 and exactly 3 pushes. The report keeps historical threshold hits and
exact-line win/push/loss records separate.

## Reproducible helper

`prop_research.py` accepts typed Python records or JSON, runs offline and requires the
same numpy/scipy environment as the evaluator. Supply inspected sources or attributable
user-provided logs; the helper does not fetch current data or establish a live price.

```powershell
python nfl_prediction_engine/prop_research.py nfl_prediction_engine/examples/prop_research.synthetic.json --output nfl_prediction_engine/review_artifacts/prop_research.synthetic.result.json --markdown nfl_prediction_engine/review_artifacts/prop_research.synthetic.preview.md
```

The included fixture and preview are entirely fictional, not picks. For real research,
replace the example with source-backed inputs. A JSON board is `{ "reports": [ ... ] }`;
each report contains:

| Field | Meaning |
|---|---|
| `player`, `stat`, `season`, `current_role`, `as_of` | Identity, explicit comparable role and timezone-aware analysis cutoff |
| `games` | One player's completed games: unique `game_id`, `completed_at`, `season`, `role`, `stats`, `evidence`, optional `participated` |
| `stats` | Named results and opportunities, e.g. `receptions`, `receiving_yards`, `targets`, `routes`, `passing_attempts`; null or omission means missing |
| `thresholds` | Whole-number at-least targets; these are not assumed sportsbook offers |
| `analyst_view` | Optional `selection`, `stance`, `reason`, `counterargument`, `falsifier`, evidence list and conditions list |
| `offers` | Optional exact `game_id`, `side`, `line`, `odds`, `book`, evidence and same-book/same-line `other_side_odds` |
| `forecast` | Optional independent `mean`, `distribution`, `sd`, `method`, evidence and `model_status` |
| `critical_inputs` | Confirmed, unknown or unconfirmed facts in the evaluator's typed format |
| `disagreement_review` | Optional documented large-gap investigation; see NFL-MODELS.md |
| `shrink_weight` | Optional model weight; default 0.25. Choose from the policy range for a stated reason, never to force a result |

Evidence records contain `ref`, `kind`, `as_of` and an optional `note`. The effective
timestamp must have a timezone; keep retrieval details and provider definitions in the
note or source record. Games not completed by the cutoff, unavailable result evidence
and inactive entries are listed as exclusions. Duplicated games or invalid/non-finite
results are errors, not negative opinions about a candidate.

One-sided alternate offers are retained. Without the opposite price, the helper reports
the offer and independent forecast if supplied but does not invent a two-way fair market.
Without a forecast, it still reports production, analyst view and all offers. Forecasts
do not arise automatically from historical hits. Model PASS never overwrites analyst stance.
JSON preserves the source ledger and full evaluator records; Markdown is a readable summary.

The helper does not mechanically rank all lower thresholds ahead of harder ones or create
a hidden composite score. The analyst chooses the ranking from the case, uncertainty and
price. Every supplied report, threshold and offer remains available for that review.

## Model-policy repair and validation

The old combination of 25% model weight, two-point minimum adjusted edge and a hard
eight-point disagreement veto excluded ordinary -110/-110 bets by construction. Version
1.2 replaces the veto with an evidence-backed investigation of quote/settlement,
role/inputs and distribution/sensitivity. Other numerical eligibility checks remain.
This is work the analyst completes, not a user approval request. The displayed break-even
price is a reference under the current adjusted estimate; a new quote changes the market
inputs and must be evaluated again rather than treated as an automatic BET trigger.

Treat the policy as a conservative heuristic, not demonstrated accuracy. Keep timestamped
analyst recommendations, conditions, model verdicts and full quotes before games. Later,
record outcomes, pushes/voids and same-line closing prices. Compare policies on chronological
held-out games using calibration, coverage, price movement and actual-price ROI; do not
select a policy just because it emits more bets or looks best on the tuning sample.
Log passes and declined candidates too, so suppression and selection bias can be audited.
