# NFL projection, settlement, evaluation and profile conversion

**Optional layer.** Bets are found and judged by performance against the line plus game-plan
context (`../shared/PROP-RESEARCH.md`, KBA 11). The models below are used only when the user asks for
price math (EV, fair odds, a model verdict), or as one context lens: a ratings projection of the
spread or total can inform the expected script, but it never ranks or vetoes a pick. Report the
evaluator's BET/PASS only when it was requested, beside the performance read, not in place of it.

| Layer | Code | Output |
|---|---|---|
| Evidence | `team_profiles/2026/sources/` capture scripts, `convert_profile.py` | Dated captures, audited Markdown profiles, JSON extraction records |
| Game logs | `nfl_game_logs.py` (NBA: `nba_game_logs.py`) | Per-player game logs from nflverse play-by-play, tagged with opponent, venue, prime time, division, spread, QB, rest and weather |
| Research | `prop_research.py` (both sports) | Recent and situational windows against the line, lens summary, at-least counts, opportunity, volume × rate projection, analyst call and every quoted candidate retained |
| Ratings | `sports_sim/team_ratings.py`, `team_ratings_build.py` | Opponent-adjusted team ratings from a team-strength prior; game projections (`team_profiles/2026/ratings/`) |
| Math | `sports_sim/` (package) and `../shared/sim_toolkit.py` (standalone copy) | Projections and win/push/loss settlement distributions |
| Decision | `../shared/track_a_evaluator.py` | `Evaluation`: BET, PASS, DIAGNOSTIC or ERROR, with a brief and a log row |

`prop_research.py`, `track_a_evaluator.py` and `sim_toolkit.py` live in `../shared/` because both
sports use them; this folder's `pytest.ini` puts `../shared` on the import path. For a script run
from here, add it yourself (`$env:PYTHONPATH = "..\shared"` in PowerShell). Dated scripts in this
folder and in `review_artifacts/` were written before the move and need that setting to rerun.

## Profiles as pricing inputs

`convert_profile.py` converts the 32 Markdown profiles in `team_profiles/2026/` to JSON.
Bold is typography, not verification, so every metric carries a `status`:

- `source_supported`: matched to the reconciled evidence the profile links to
  (`sources/week5-refresh-evidence.json`) at the displayed precision, rank included;
  the matching evidence path is in `source_refs`.
- `parsed`: extracted but not matched (for example the nominal defensive front).
- `assumed` / `derived`: the value's own qualifier says estimate/UNVERIFIED or derived.
- `unverified`: the profile marks it UNVERIFIED; no value is carried.

Metrics also carry a canonical `key` (`off_epa_play`, `def_epa_pass_allowed`,
`blitz_rate`, `qb_epa_per_play:<player>` ...), a typed `rank` (`T-21/32`), their own
sample `window` and `provider` where the sentence names them, the trailing qualifier
and sample size, and the bullet's links. A `4-3` front is a category, not the number 4.
A token that does not fit the metric grammar is kept as text with a warning.

Weapons are read by exact header. Route share (a percentage) and route count (provider
routes, from a column or the unambiguous "N provider routes" note) are separate fields;
status/role notes, UNVERIFIED cells and the raw row are kept.

`TeamProfile` is the permissive extraction record. For pricing use
`schema_validator.pricing_inputs(profile)`, which raises `PricingReadinessError` unless the
profile has all six sections, a source hash, update time, sample window, upcoming fixture
and source-supported EPA inputs. It does **not** certify availability: starters and actives
change after the profile is written and go to the evaluator as critical inputs.

Each JSON records the SHA-256 of its Markdown and the converter version, and is written
atomically. `load_profile_json(md)` refuses a JSON whose hash no longer matches. A failed
conversion moves any older JSON aside as `.json.stale`.

The snapshot's `week`, `opponent`, `is_home` and `venue` describe the next scheduled
fixture. On a bye, `is_bye` is true and `bye_week` records the skipped week. `neutral_site`
is kept separately from the NFL home/away designation; a neutral projection must use
`hfa=0` (the evaluator rejects anything else). Historical passer order does not confirm
the upcoming starter.

## Projection: team ratings with a team-strength prior

Game projections come from opponent-adjusted team ratings that start from a team-strength
prior (`sports_sim/team_ratings.py`). Play-level EPA is fitted as
`intercept + off[offense] + def[defense] + home edge` by ridge regression centred on each
team's **prior** rather than on league average:

- **Prior:** last season's opponent-adjusted EPA/play, carried over at `rho_off` / `rho_def`
  (fitted: 0.5 / 0.6; nflverse 2025 play-by-play for 2026).
- **Update:** each 2026 play moves the rating away from the prior; `lam_off` / `lam_def`
  (fitted: 300 / 600 plays) are KBA 02's stabilisation constants. Opponents enter through
  the design matrix, so the ratings are opponent-adjusted. Offense earns trust faster than
  defense, as KBA 02 expects.
- **Points:** `margin = points_per_epa * [(off_home + def_away) - (off_away + def_home)] + hfa`,
  `total = total_intercept + total_per_epa * [...sum...]`, fitted on 2025 results (about 46
  points per EPA/play, HFA about 2.1).

```bash
python team_ratings_build.py fit             # 2024 -> 2025 fit, 2026 held-out validation
python team_ratings_build.py build --week 6  # ratings before week 6 + week 6 projections
```

`fit` writes `rating-params.json` and `validation.json`; `build` writes
`ratings-2026-before-week<N>.json` and `projections-2026-week<N>.json` (with the nflverse line,
anchor gaps, the prior-only and old-method margins, and QB flags). `build` refuses a 2026
capture that is missing any completed game before the target week; `--allow-missing`
overrides it and is recorded. See `team_profiles/2026/ratings/README.md` for the results and
the known gaps (QB changes and prior-season QB injuries are not modelled).

```python
import json, sports_sim as ss
params = json.load(open("team_profiles/2026/ratings/rating-params.json"))["mapping"]
r = json.load(open("team_profiles/2026/ratings/ratings-2026-before-week6.json"))["teams"]
proj = ss.nfl_rating_projection(r[home]["off"], r[home]["def_"], r[away]["off"], r[away]["def_"],
                                hfa=params["hfa"],  # 0 at a neutral site
                                points_per_epa=params["points_per_epa"],
                                total_intercept=params["total_intercept"],
                                total_per_epa=params["total_per_epa"])
```

The ratings are already shrunk toward each team's prior, so no further regression weight is
applied. Pass `opponent_adjusted=True` and the ratings file's `strength_prior` text to
`GameProjection`.

### Legacy: `nfl_projection` (league-average shrinkage)

`nfl_projection` keeps 25% of a team's offensive and 15% of its defensive EPA deviation and
puts the rest on **league average**. With no team prior, every team is pulled toward
average and spreads compress toward pick'em. On 2025 games the market favourite was
projected shorter (or flipped) in 241 of 256 games, at an average projected margin of 2.4
against the market's 5.5. Its defaults are illustrative, not fitted. The evaluator treats a
game-market projection without opponent adjustment and a named team-strength prior as
DIAGNOSTIC. It remains for reproducing older analyses.

Uncertainty in the mean is not game variance. Do not widen the SD to "cover" an unknown
starter: price each plausible state of a critical input as a `Scenario`. If the decision
flips between scenarios, the evaluator returns PASS.

## Settlement

Every priced wager is one distribution over win, push and loss at the exact line.

- `nfl_spread_cover_prob(proj_margin, spread_home, margin_sd, key_adjust=True,
  match_moments=False)` returns `p_cover`, `p_push`, `p_loss`, `p_cover_no_push`, the priced
  `spread_home`, the model id and status, and the priced distribution's actual `mean`/`sd`
  next to the `latent_mean`/`latent_sd` it was built from.
- `key_adjust=False` is the continuous Normal (`normal_continuous_v1`, status `baseline`):
  no push mass, so whole-number lines PASS.
- The key-number model (`nfl_key_number_v1`) multiplies rounded-normal integer bins by fixed
  factors so that at latent N(0, 13.5) the combined ± key mass equals `NFL_KEY_NUMBERS`.
  Reweighting moves the moments (latent 7 / 13.5 → mean 5.92, SD 12.60), so by default its
  inputs are latent parameters; `match_moments=True` solves them so the priced distribution
  has exactly the requested mean and SD. It is an **uncalibrated heuristic**: the evaluator
  treats its prices as diagnostic until the conditional distribution is evaluated on
  held-out historical games from free sources (nflverse results). Sum-to-one, symmetry and
  the exact transfer of key mass between adjacent half-point lines are coherence checks,
  not calibration.
- `nfl_spread_push_prob` is only a lookup of the pooled absolute-margin prior; it is not the
  push probability of a particular signed spread.
- Props: `prop_over_under_push(mean, line, dist, sd, settlement=...)` (KBA 05 §5.4).
  `anytime_touchdown_prob` is the ordinary Poisson `1 - exp(-lambda)`; a zero-truncated
  Poisson would exclude zero and cannot price this event.

EV with push refunds is `p_win * (decimal - 1) - p_loss` (`ev_with_push`); Kelly uses
`P(win | settled)` (`kelly_with_push`). Compare conditional probabilities with two-way
market prices, which exclude pushes. `ev_per_unit` and `kelly` are binary helpers and
treat every non-win as a loss.

## Evaluation

```python
from datetime import datetime, timezone
import sports_sim as ss
from track_a_evaluator import (CriticalInput, Evidence, GameProjection, MarketLines, Quote,
                               evaluate, spread_model)

# Placeholders throughout: real prices and statuses come from a capture or a user paste.
seen = datetime.now(timezone.utc)
quote = Quote("<game_id>", "spread", "AWAY +3.5", 3.5, odds=<price>, other_side_odds=<other side>,
              book="<book>", evidence=Evidence("<where the price was seen>", "user_supplied", seen))
result = ss.nfl_spread_cover_prob(proj["margin"], -3.5, key_adjust=False)  # home laying 3.5
model = spread_model(result, side="away", line=3.5, method="team-ratings projection, normal margin",
                     inputs=(Evidence("team_profiles/2026/ratings/ratings-2026-before-week<N>.json",
                                      "derived", <built_at>), ...))
e = evaluate(quote, model, critical_inputs=(CriticalInput("AWAY starting QB", "confirmed", "...", Evidence(...)), ...),
             projection=GameProjection("<home>", "<away>", proj["margin"], proj["total"], "home", params["hfa"],
                                       "2026 Weeks 1-<N-1>", opponent_adjusted=True,
                                       strength_prior=<ratings file "strength_prior">, priors=(...)),
             market_lines=MarketLines(spread_home=<market spread>, total=<market total>, evidence=Evidence(...)),
             shrink_weight=0.25, now=datetime.now(timezone.utc))
print(e.to_brief())   # Inputs -> Method -> Anchor check -> Numbers -> Verdict
row = e.log_row()     # both sides' prices, line, book, quote time, settlement basis
```

`evaluate()` returns:

- **ERROR** for invalid or inconsistent input (non-finite numbers, a shrink weight outside
  0.15–0.35, a model priced at a different line, a future-dated quote, a game market without
  its independent projection). An error is never a verdict.
- **DIAGNOSTIC** when the numbers are computed but cannot be staked: an assumed or derived
  price, an uncalibrated model, a parlay, a game projection without opponent adjustment and
  a named team-strength prior, or `mode="diagnostic"`.
- **PASS** with every reason: stale quote (default 60 minutes) or stale critical status
  (24 hours), an unconfirmed critical input, a whole-number line without push mass, a failed
  anchor on the independent projection, a priced distribution not centred on that
  projection or with an SD off the empirical table, a disagreement over 8 points without an
  evidence-backed `DisagreementReview` (or over 5 without a named market gap or review),
  a post-shrink edge under 2 points, non-positive EV at the
  offered price, or a decision that flips across scenarios.
- **BET** only when none of those apply. The brief adds a quarter-Kelly reference; KBA 08
  still says flat units until calibration is validated, and the operator rechecks the price
  and status before placing.

`Policy` holds the KBA 09 numbers; it can be tightened but not loosened. Edge versus the
fair market and margin over the price's break-even are different quantities, and both are
reported: at −110, a 2-point edge over a 50% fair price is still −0.007 per unit.

### Large gaps: investigate instead of discarding

Version 1.2 replaces `Policy.pass_gap` with `Policy.review_gap`. The default 25% model weight,
two-point minimum adjusted edge and old eight-point veto could never qualify an ordinary
−110/−110 market: an eight-point raw gap becomes 52%, below the price's 52.38% break-even.
Increasing the gap then triggered the veto. The fix keeps the shrinkage and value checks,
but a gap above eight points can proceed after a sourced investigation:

```python
from track_a_evaluator import DisagreementReview

review = DisagreementReview(
    explanation="Explain the supported reason for the model/market gap",
    quote_check="Findings from same-book line, prices and settlement verification",
    input_check="Findings from current role, availability and opportunity verification",
    distribution_check="Findings from zeros, dispersion and downside sensitivity checks",
    evidence=(captured_quote_evidence, current_role_evidence),
)
# Supply disagreement_review=review to evaluate(). It does not waive any other check.
```

This is the analyst documenting work, not user approval or proof of calibration. At an exact
eight-point gap, the ordinary explanation rule applies (floating-point tolerance is explicit).
The result also exposes the adjusted model's break-even price at the exact line. A better
price must still satisfy every other model-value check; it is not a promise the market offers it.

Keep a chronological research record, including analyst recommendations, model passes and
declined candidates. Evaluate calibration, price movement, settlement and ROI at actual prices
on later outcomes before claiming that a revised policy preserves or improves accuracy.

## Historical profile refresh pipeline (Week 5)

The dated scripts are in the [historical profile scripts archive](../_archive/historical-research-2026/nfl/profile-scripts/). They document the release, not the current routine refresh.

Captures are immutable and resolved through `week5-source-manifest.json` with byte and hash
checks (`capture_lib.py`); a failed re-fetch keeps the previous capture only as an explicit
`last_known_good`. `apply_week5_refresh.py` stages all profiles, the index, the converted
JSON and `week5-hypotheses.json`, audits the staged set, and only then replaces the active
files and writes `team_profiles/2026/active-release.json` with every file's hash. The audit
fails if the active set differs from that release.

Profile Section 0 reports a directional EPA component (supported / contradicted /
insufficient sample / not tested) separately from the mechanism, which stays Inconclusive
without compatible charting. Section 5 levers are screening candidates ranked against
32-team baselines, with falsifiers pre-registered in `week5-hypotheses.json` before the game.

Profile source freezes remain in force: Sharp charting is Weeks 1–3, baseline injury
tables are Week 4 with the captured TB/DAL Monday estimates, and route shares and flagged
YPRR remain UNVERIFIED. The dated September 24 matchup scripts are historical diagnostics
(see their docstrings); the September 20 market audit's "+2 points and positive EV at the
offered price" rule is now the evaluator's rule.
