# NFL Statistical Foundations

**Use this file for:** knowing which football metrics actually predict future results, which ones
mislead, and what specific inputs the simulation toolkit (`05-simulation-and-calibration-toolkit.md`)
needs you to gather. Replaces the football half of the former KBA 04.

---

## 0. Cross-cutting principles

1. **Rate over counting.** Per-play and per-drive, not per-game. Raw per-game totals confound
   quality with volume and pace.
2. **Opponent-adjust.** Any metric not adjusted for schedule strength is partly a measure of who
   the team played.
3. **Prefer process metrics to results metrics.** EPA over points. Results metrics contain more
   luck and regress harder.
4. **Strip garbage time** where the data source allows.
5. **Check the sample against the stabilization points in `_core_kb/02-form-recency-and-stabilization.md`**
   before trusting anything.

For player props, actual per-game production is essential descriptive evidence: show receptions,
yards and touchdowns at relevant thresholds alongside the opportunities that produced them.
"Rate over counting" does not mean hiding game results or refusing to discuss recent hit counts.
Use rates and role to explain repeatability, retain zero games, and separate historical support
from next-game probability. See `shared/PROP-RESEARCH.md` and `shared/prop_research.py`.

Every simulation in KBA 05 needs two things per team: a **scoring-rate estimate** and a **pace or
volume estimate**.

---

## 1. NFL / College football

**Simulator inputs:** offensive and defensive EPA per play (split by pass and rush), pace/plays
per game, plus league averages.

| Metric | What it is | Notes |
|---|---|---|
| EPA per play | Expected points added, offense and defense | The best public single metric; split pass and rush |
| Success rate | Share of plays gaining sufficient yardage for down/distance | Stability complement to EPA, which is tail-sensitive |
| DVOA | Opponent-adjusted efficiency | Good, opponent-adjusted by construction |
| Pressure rate / sack rate | Pass rush and protection | Pressure rate is more stable than sack totals |
| Explosive play rate | 20+ yard gains | Drives variance; matters for totals |
| Points per drive | Scoring efficiency | Better than points per game (pace-adjusted) |
| Pass rate over expectation | Coaching tendency | Stabilizes fast; useful for prop volume |

**Traps:** yards per game (volume and pace confounded); third-down and red-zone conversion rates
(highly unstable, regress hard); turnover margin (near-random year to year); any full-season
average during the first month; special teams (extremely noisy).

**Key numbers:** NFL spreads cluster on 3 and 7 because margins do. Half-point movement across
those numbers is worth substantially more than elsewhere on the curve.

---

## 2. Minimum viable inputs for a simulation

| Sport | Inputs |
|---|---|
| NFL / CFB | Off EPA/play, Def EPA/play, plays per game (both); league scoring average |

Game margins and totals come from the **team ratings** in `team_profiles/2026/ratings/`
(see `NFL-MODELS.md`): opponent-adjusted nflverse EPA/play that starts from a team-strength
prior (last season, regressed) and updates with this season's plays. Four weeks of raw EPA
shrunk toward league average is not a team-strength estimate. It made strong favourites
look like pick'ems and fails the market anchor in most games.

The persistent profiles in `team_profiles/2026/` carry the descriptive inputs (cumulative
Sumer EPA, success rate, personnel, PROE) with their sample windows labeled. Read them
through `schema_validator.pricing_inputs()`, which returns only source-supported values with
their window, provider and source references. Their EPA is unadjusted and is context for the
matchup, not the projection input.

A scalar EPA number loses most of what matters about it. Carry these with every projection
(`track_a_evaluator.GameProjection` and `ModelResult` hold them):

- **Named priors** with sources: the team-strength prior (`strength_prior` in the ratings
  file), the fitted mapping in `rating-params.json` (points per EPA, HFA, total), and any
  other assumption. The defaults in `nfl_projection()` are illustrative, not fitted.
- **Effective sample window** of each input (a four-game unadjusted average and a mature,
  QB-confirmed estimate are not the same input) and whether it is **opponent-adjusted**.
  Provider series do not mix: Sumer cumulative EPA and nflverse game EPA differ in play
  definitions and sign conventions for defense.
- **Venue**: a neutral site means `hfa=0`; the evaluator rejects any other value.
- **Availability scenarios**: starter vs replacement QB, line combinations, the skill
  players a role depends on. Price each plausible state separately; if the decision flips,
  the answer is PASS until the fact is confirmed. Secondary unknowns can use labeled
  free-source baselines and continue.

Uncertainty about the **mean** (who plays, how good a four-game sample really is) is not the
same as game-to-game variance. Express the first as scenarios or a shifted mean, and keep the
priced SD matched to the empirical table; widening the SD to absorb an unknown starter does
not resolve the unknown.
