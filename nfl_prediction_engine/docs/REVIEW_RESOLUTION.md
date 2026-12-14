# NFL engine review — resolution record

Resolves [ARCHITECTURE_REVIEW.md](ARCHITECTURE_REVIEW.md) (October 6, 2026). Changes made
October 7, 2026. The review's probe script and captured results in `review_artifacts/` are
left as the historical record; every probe is now a regression test in `tests/`.

Validation after the changes: **341 tests pass** (`python -m pytest` in
`nfl_prediction_engine/`), the standalone self-test passes **50 checks** and exits nonzero on
failure, the NBA engine's 18 tests (which import `sim_toolkit.py`) pass, and the Week 5 audit
passes on the staged set and on the published set, including the release-hash check.

| # | Finding | Resolution | Pinned by |
|---|---|---|---|
| 1 | Checks were optional calls | `track_a_evaluator.py`: typed quote, evidence, critical inputs, projection, settlement and policy; `evaluate()` returns BET / PASS / DIAGNOSTIC / ERROR with a brief and log row. KBA 05 §0, KBA 09 Track A and KBA 11 Track A route verdicts through it | `test_track_a_evaluator.py` |
| 2 | 2-point edge without positive EV | Evaluator requires edge ≥ 2 pp **and** push-aware EV > 0 at the offered price; brief shows edge vs fair and margin over break-even separately; KBA 01 §4, KBA 09 | `test_two_point_edge_without_positive_ev_is_a_pass` |
| 3 | Typography labelled as verification; provenance lost | Metric `status` (parsed / source_supported / derived / assumed / unverified); reconciliation against the linked evidence JSON; qualifiers propagate; links, raw text, window, provider, sample size and source refs kept per metric; snapshot update time, window, header links, evidence file | `test_typed_metrics_against_markdown_and_evidence`, `test_qualified_numeric_estimate_is_an_assumption_not_verified`, `test_links_are_preserved_per_bullet` |
| 4 | Weapons: route share read as count, notes dropped | Exact header map; `route_share_pct` vs `route_count` (+ basis from column or unambiguous "N provider routes" note); position, explosives, status note, flags, UNVERIFIED cells, raw row | `test_all_active_profiles_against_markdown`, `test_route_share_is_never_read_as_a_route_count`, `test_legacy_route_count_headers` |
| 5 | Generic numeric parsing | Value [unit] [(rank)] grammar with typed `T-N/M` ranks; fronts as categories; paren/bold-aware clause splitting that ignores decimals and initials; canonical keys; unparsed tokens kept as text with a warning | `test_grammar_rejects_bundled_tokens_instead_of_guessing`, `test_context_does_not_split_on_decimals_or_previous_values` |
| 6 | Prop settlement shifted mass | Discrete: strict over / exact push / strict under for any line. Continuous: explicit `settlement="integer"` (both continuity boundaries) or `"continuous"`, no default. Both copies | `TestNormalProps`, `TestNegativeBinomialProps`, parity tests |
| 7 | Invalid inputs passed or reached staking | NaN anchor raises; odds, probabilities, weights, SDs (`is None` defaults), Kelly controls, copula and scoring inputs validated; schema rejects NaN, impossible ranks/percentages/counts; `pricing_inputs()` is the strict pricing gate | `test_invalid_inputs_raise`, `test_schema_rejects_impossible_metrics`, `test_extraction_record_is_permissive_but_pricing_gate_is_not` |
| 8 | Push probabilities vs binary EV/Kelly | `ev_with_push`, `kelly_with_push`; evaluator consumes a `Settlement` and compares P(win \| settled) with the two-way market | `test_push_aware_ev_and_kelly` |
| 9 | Key-number model moved its moments | Returns actual `mean`/`sd`, latent parameters, model id and `uncalibrated_heuristic` status; `match_moments=True` solves the latent parameters; evaluator treats it as diagnostic and checks priced moments against the projection | `TestKeyNumberMoments`, `test_uncalibrated_key_number_model_is_diagnostic_and_moment_checked` |
| 10 | Re-anchoring concealed a failed check | Evaluator anchors only the declared independent projection and records a failure as PASS; September 24 scripts labelled historical diagnostics (docstring + runtime banner) | `test_failed_independent_anchor_is_a_pass_even_after_blending` |
| 11 | Receiving-yards formula; blanket lognormal | KBA 06 §3: targets × catch rate × yards/reception; KBA 05 §5.1: lognormal narrowed to established roles, mixtures for zero atoms | documentation |
| 12 | Uncertainty and opponent adjustment only in prose | `GameProjection` carries named priors with evidence, sample window, opponent-adjustment flag, venue (neutral requires `hfa=0`); scenarios must not flip the decision; guide §2D separates analysis from betting eligibility | `test_decision_flip_under_a_scenario_is_a_pass`, invalid-record tests |
| 13 | Copula accepted invalid matrices | Shape, symmetry, unit diagonal, range and PSD validation; MC SE and recovered marginals; parlays diagnostic in the evaluator | `TestCopulaValidation`, `test_parlays_are_research_only` |
| 14 | Captures overwritable; non-atomic publication | `capture_lib.py`: write-once captures, explicit `last_known_good`, manifest-resolved hash-verified reads, atomic writes; staged + audited publication with `active-release.json`; JSON bound to its Markdown hash, stale JSON refused or moved aside | `test_capture_lib.py`, `test_published_json_is_bound_to_current_markdown`, `test_stale_json_is_refused_and_failed_conversion_moves_old_json_aside` |
| 15 | One EPA sign scored as Confirmed/Falsified | Two-part scorecard (directional component vs mechanism); levers screened against 32-team baselines; falsifiers pre-registered in `week5-hypotheses.json`; profiles regenerated from unchanged evidence (see WEEK5-VERIFICATION addendum) | audit asserts the new labels and rejects `**Confirmed.**`/`**Falsified.**` |
| 16 | Market completeness inferred from overround | Zero-margin market accepted; underround needs `allow_underround`; results checked in [0, 1]; `overround()` with `hold()` as a documented alias; KBA 01 §3 | `test_fair_complete_market_and_underround`, `test_additive_devig_cannot_return_a_negative_probability` |
| 17 | Drawdown and scoring diagnostics | Running peak starts at the opening bankroll; Brier/log loss/calibration table require aligned 1-D binary outcomes; log columns include both sides, line, book, quote time, basis and settlement; KBA 05 §7 compares with the market on the same games | `test_drawdown_counts_from_opening_bankroll`, `TestScoringValidation`, `test_record_and_log_row_are_serializable` |
| 18 | Tests missed semantics | Counterexamples pinned, evaluator fixtures, semantic conversion checks, capture tests, broader package/standalone parity, self-test exit status | the suites above, `test_standalone_self_test_exits_zero` |

## Still open (by design or outside this change)

- **No model is calibrated.** The key-number heuristic stays diagnostic until its conditional
  distribution is evaluated on held-out historical games (free nflverse results). The Normal
  baseline is eligible only through shrinkage, as before. Whole-number spreads and totals
  therefore PASS today unless priced by a validated push-aware model.
- ~~The EPA projection coefficients, scoring baseline and HFA are still illustrative priors.~~
  Resolved 2026-10-11: `sports_sim/team_ratings.py` and `team_ratings_build.py` fit
  opponent-adjusted ratings with a team-strength prior (2024 -> 2025 fit, 2026 held out;
  `team_profiles/2026/ratings/`). `nfl_projection` keeps its illustrative defaults as legacy.
- ~~Profiles are not opponent-adjusted; the evaluator records that as a caveat.~~ The profiles
  still are not, but game projections now come from the ratings, and evaluator 1.1.0 returns
  DIAGNOSTIC for a game projection without opponent adjustment and a team-strength prior.
- The week-specific capture/build/apply scripts are fixed in place; the next weekly refresh
  should copy them (with `capture_lib.py`) rather than the older week scripts.
- Qualitative rules the review lists as delegated to the analyst (swapped-teams test,
  language rules) remain prose in KBA 07/09.
