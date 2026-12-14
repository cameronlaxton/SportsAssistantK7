# KBA 05 — Simulation and Calibration Toolkit

**Optional since 2026-12-14:** the default workflow is performance against the line plus context
(KBA 11 §2); it does not need probabilities, devigging or EV. Use this file only when the user asks
for price math or a probability model.

**Use this file for:** producing an actual probability, not an opinion. If you have a code
sandbox, use it. Everything here has been executed and verified; the companion file
`sim_toolkit.py` is a working reference implementation you can paste in and call directly
(`python sim_toolkit.py` runs a 50-check self-test and exits nonzero if any check fails).

**The helpers compute; they do not decide.** Any caller can turn numbers into an EV or a
Kelly fraction. A model-qualified Track A BET comes from
`track_a_evaluator.evaluate()` (upload it beside `sim_toolkit.py`), which refuses to return
BET unless the quote, evidence times, critical inputs, model status, anchor, settlement
and edge rules all pass together. Report the analyst's view separately: a model PASS does not
block investigation or a qualitative recommendation. Diagnostics and assumed prices do not
establish quantitative value. See `shared/PROP-RESEARCH.md` for the research-first workflow.
`sim_toolkit.py` and `track_a_evaluator.py` live in `shared/`, since both sports use them.

**Requires:** numpy and scipy only. No API, no database, no network.

---

## 0. The workflow, in order

1. Gather inputs (`nfl_statistical_foundations.md` says which; `_core_kb/10-data-sources.md` says where),
   each with its source and effective time. Mark every critical input (starting QBs, key linemen,
   weather) confirmed, unconfirmed or unknown.
2. Project the game or the prop: a mean, and a variance. Keep this **independent** projection.
3. **Check against the market.** For game markets, compare the independent projection to current
   lines before computing an edge; the evaluator's game-anchor rules still apply. For props,
   investigate large probability gaps with the quote, role and distribution checks; there is no
   game anchor or automatic maximum disagreement. Never alter inputs merely to force agreement.
4. Convert to a **settlement distribution** for the exact line: P(win), P(push), P(loss).
5. Devig the two-way market at the same book and line (KBA 01) and compare on the same basis
   (P(win | settled) against the no-push market probability).
6. Shrink toward the market (w = 0.15–0.35).
7. Decide with `evaluate()`: post-shrink edge of at least 2 points **and** positive push-aware EV at
   the offered price, with every other model-value check passed. Large gaps need an evidence-backed
   review. Report the analyst recommendation independently, including when the model passes.

Step 3 is the one everyone skips and the one that catches nearly every real error.

---

## 1. The variance reference table

Every probability you produce is a function of two things: where you center the distribution, and
how wide it is. Getting the width wrong is the most common way to produce confident nonsense.

**Empirical standard deviations `[drifts — verify per era]`:**

| League | Margin SD | Total SD | Implied per-team SD | Implied score correlation |
|---|---|---|---|---|
| NFL | 13.5 | 10.5 | 8.6 | −0.25 |
| NCAAF | 16.0 | 13.0 | 10.3 | −0.20 |
| NBA | 11.5 | 15.5 | 9.7 | +0.29 |
| NCAAB | 11.0 | 14.0 | 8.9 | +0.24 |
| MLB | 4.2 | 4.6 | 3.1 | +0.09 |
| NHL | 2.2 | 2.4 | 1.6 | +0.09 |
| Soccer | 1.75 | 1.65 | 1.2 | −0.06 |

The last two columns are derived, not measured, from the identity:

```
margin_var = 2 s² (1 − ρ)        total_var = 2 s² (1 + ρ)
```

**Read the correlation column.** In the NBA the two teams' scores are *positively* correlated
(+0.29): shared pace means fast games are high-scoring for both sides. In the NFL they are
*negatively* correlated (−0.25): game script means blowouts have one team scoring and the other
not. This is why you cannot model the two teams as independent and expect the margin and the total
to both come out right.

---

## 2. Method A — Normal model (default for any margin sport)

Fastest and, for game markets, usually as good as anything more elaborate.

```python
from scipy import stats

def p_home_ml(proj_margin, margin_sd):
    return 1 - stats.norm.cdf(0, proj_margin, margin_sd)

def p_cover(proj_margin, spread_home, margin_sd):
    # spread_home = -3.5 means home laying 3.5
    return 1 - stats.norm.cdf(0, proj_margin + spread_home, margin_sd)

def p_over(proj_total, line, total_sd):
    return 1 - stats.norm.cdf(line, proj_total, total_sd)
```

Verified outputs `[firm]`:

| Situation | Result |
|---|---|
| NFL 3-point favorite (sd 13.5) | 58.8% moneyline |
| NBA 6-point favorite (sd 11.5) | 69.9% moneyline |
| Cover probability exactly at the number | 50.0% |

**Inverting** is just as useful: `margin = norm.ppf(p) × margin_sd` converts a market moneyline
into the market's implied margin, so you can compare your projection to the market on the same
scale.

**Caveat:** the Normal is smooth, and real football scores are lumpy around 3 and 7. For NFL
spreads near key numbers, a Normal model misprices half-points. Either use a score distribution
with the real mass at key numbers, or avoid claiming precision on 2.5 vs 3.5.

The continuous Normal also has **no push mass**, so it cannot price a whole-number spread or total;
the evaluator PASSes those. `nfl_spread_cover_prob()` offers a key-number distribution, but it is an
**uncalibrated heuristic**: reweighting the integer bins moves its moments (latent mean 7 / SD 13.5
prices a distribution with mean 5.92 and SD 12.60). It reports the actual `mean`/`sd`, can solve the
latent parameters with `match_moments=True`, and stays diagnostic-only until its conditional
distribution is evaluated on held-out historical games. Sum-to-one and symmetry tests are not
calibration.

---

## 3. Method B — Possession-level Monte Carlo, and the calibration lesson

This is the method most people reach for, and the naive version is **badly wrong**. Verified
result:

```
IID possession simulation, NBA, ~99 possessions per side:
  per-team score sd  = 11.6   (roughly right)
  margin sd          = 16.5   (empirical value is 11.5 — 43% too wide)
  team score corr    = +0.00  (empirical is about +0.29)
```

The per-team variance is fine. The **margin** variance is badly inflated because simulating each
team independently throws away the correlation between their scores. The consequence is not
academic: on a −5.5 spread, the naive simulation and the variance-calibrated one differ by
**2.4 percentage points** of cover probability, which is larger than any edge you are hunting for.

**The fix — never skip this:**

```python
def calibrate_sd(samples, target_sd):
    """Rescale a simulated distribution to a known empirical sd, preserving its mean."""
    samples = np.asarray(samples, float)
    return (samples - samples.mean()) * (target_sd / samples.std()) + samples.mean()
```

**General rule: any simulator you build must have its output variance checked against the
empirical table in section 1 before its probabilities are used.** If your simulated margin sd is
not close to the league's real margin sd, your probabilities are wrong no matter how sound the
per-possession logic looked.

Given that the calibrated Monte Carlo converges to approximately what the Normal model gives you
anyway, the practical advice is: **use the Normal model for game markets** unless you specifically
need the full score distribution (for correlated same-game legs, alternate lines, or exact-score
markets).

---

## 4. Method C — Poisson and Dixon-Coles (soccer, hockey)

For low-scoring sports, model goals as Poisson draws from team strength multipliers:

```
λ_home = league_avg_goals × attack_home × defense_away × home_advantage
λ_away = league_avg_goals × attack_away × defense_home
```

Then build the full scoreline matrix. The **Dixon-Coles correction** adjusts the four lowest
scorelines (0-0, 0-1, 1-0, 1-1), where independent Poisson is known to misfit:

```python
def _dc_tau(x, y, lh, la, rho):
    if x == 0 and y == 0: return 1 - lh * la * rho
    if x == 0 and y == 1: return 1 + lh * rho
    if x == 1 and y == 0: return 1 + la * rho
    if x == 1 and y == 1: return 1 - rho
    return 1.0

def score_matrix(lh, la, rho=-0.05, max_goals=10):
    M = np.zeros((max_goals + 1, max_goals + 1))
    for x in range(max_goals + 1):
        for y in range(max_goals + 1):
            M[x, y] = (stats.poisson.pmf(x, lh) * stats.poisson.pmf(y, la)
                       * _dc_tau(x, y, lh, la, rho))
    return M / M.sum()
```

From the matrix you read off every market at once: 1X2 (lower triangle / diagonal / upper
triangle), totals, both-teams-to-score, correct score, Asian handicaps. Verified sanity: a
1.55/1.15 matchup yields home 45.9%, draw 26.4%, away 27.6%, over 2.5 at 50.6% — all in realistic
ranges.

The single best check on a soccer model is the **draw probability**, which should land roughly
22–30% for a typical league match. A model producing a 12% or 40% draw is broken.

---

## 5. Player props

### 5.1 Choosing the distribution

This choice matters more than fine-tuning the mean.

| Stat type | Distribution | Examples |
|---|---|---|
| High-volume, roughly symmetric | Normal | NBA points, NFL passing yards (starter with a stable role) |
| Right-skewed, positive yardage | Lognormal (approximation) | Rushing yards, receiving yards for an established role, total bases |
| Low counts, variance ≈ mean | Poisson | Goals, assists, home runs, tackles, touchdowns |
| Counts with variance > mean (overdispersed) | Negative binomial | Rebounds, receptions, strikeouts, shots |

**Overdispersion is the norm for most counting props.** Using Poisson where a negative binomial
belongs systematically understates the tails, which biases you toward unders on high lines and
overs on low ones. Verified: for a mean of 6.2, Poisson gives P(>8.5) = 17.4% while a negative
binomial with sd 2.6 gives 18.2%. The gap widens further out in the tail.

```python
def nb_params(mean, var):
    """Negative binomial (n, p) from mean and variance. Requires var > mean."""
    p = mean / var
    n = mean ** 2 / (var - mean)
    return n, p
```

**Right skew matters too.** For a projected 58 yards with sd 34, the Normal says P(over 49.5) =
59.9% while the lognormal says 50.8% — a nine-point difference on the same inputs, because the
Normal ignores that yardage distributions have a long right tail and a median below the mean.

**But the lognormal is an approximation, not a rule for every yardage prop.** It has no mass at
zero and none below zero, while a receiver can finish with 0 yards and a runner with negative
yards. Choose the family from the stat's observed support and this player's game-log residuals:

- Starter passing yards: usually Normal (KBA 06), unless the logs show a clear skew.
- Established rushing/receiving roles with rare zero games: lognormal is a reasonable start.
- Part-time or volatile roles (a real chance of 0 catches, a role change, injury return): model
  the role as a mixture — P(usage) times a positive-yardage distribution, plus the zero atom —
  or pass. A single lognormal will overprice the over at low lines.

There is no default family that is right for a particular player; this file does not establish one.

### 5.2 Estimating the mean

```
projected_stat = expected_volume × expected_rate × context_multipliers
```

Build it from volume and rate separately, never from a raw season average:

- NBA points: minutes × usage × efficiency, adjusted for opponent defense and pace
- NFL receiving yards: expected targets × catch rate × yards per reception
- MLB strikeouts: expected batters faced × pitcher K% × opponent K% relative to league × umpire

Volume is where the projection lives or dies. A player's per-minute rate is far more stable than
his per-game total, so a minutes change is the largest single driver of a prop's fair line.

### 5.3 Estimating the standard deviation

Derive it from game logs when you can. When you cannot, these are starting priors `[approx]`
only — replace them with real values as soon as you have a log:

| Prop | Rough SD |
|---|---|
| NBA points (starter, ~25 mean) | 8 – 9 |
| NBA rebounds | ~0.45 × mean |
| NBA assists | ~0.50 × mean |
| NBA 3-pointers made | ~1.3 – 1.6 |
| NFL passing yards | 60 – 75 |
| NFL rushing yards | ~0.50 × mean |
| NFL receiving yards | ~0.65 × mean |
| NFL receptions | negative binomial, sd ≈ √(1.3 × mean) |
| MLB pitcher strikeouts | 2.2 – 2.6 |
| NHL shots on goal | ~0.55 × mean |

### 5.4 Settlement and push handling

Every NFL stat settles on a whole number, and whole-number lines can push. Price the three
outcomes, not just "over":

```python
over, push, under = prop_over_under_push(6.0, 6, "poisson")              # discrete: exact
over, push, under = prop_over_under_push(6.0, 6.5, "negbin", sd=3)       # any line, strict P(X > 6.5)
over, push, under = prop_over_under_push(50, 50, "normal", sd=15,
                                         settlement="integer")            # continuous approximation
```

- **Discrete families** (Poisson, negative binomial) use strict P(X > line), the exact integer
  P(X = line) on a whole line, and strict P(X < line).
- **Continuous families** must say how the stat settles. `settlement="integer"` treats the model as
  an approximation to a whole-unit stat: over is P(Y ≥ ⌊line⌋ + 0.5), under is P(Y < ⌈line⌉ − 0.5),
  and the mass between is the push. `settlement="continuous"` is only for a genuinely continuous
  quantity. There is no default, because guessing was the old bug: shifting every line by +0.5
  returned 48.67% / 0% / 51.33% at mean 50, SD 15, line 50, and moved the entire P(X = 7) into the
  under on a negative-binomial 6.5 line.

Verified for Poisson mean 6.0 on a line of 6: over 39.4%, push 16.1%, under 44.6%. A 16% push
probability changes the effective price substantially.

**EV with a push** is `p_win × (decimal − 1) − p_loss` per unit of the original stake
(`ev_with_push`). Passing an unconditional win probability to the binary `ev_per_unit` counts every
push as a loss: win 48% / push 10% / loss 42% at −110 is +0.016 per unit, not −0.084. Kelly uses the
win probability given a settled bet (`kelly_with_push`). Compare P(win | settled) with the two-way
market, which already excludes pushes.

---

## 6. Correlation and parlays

Multiplying leg probabilities assumes independence. Same-game legs are never independent.

Use a Gaussian copula:

```python
def correlated_parlay(probs, corr, n_sims=200_000):
    k = len(probs)
    C = np.full((k, k), corr); np.fill_diagonal(C, 1.0)
    L = np.linalg.cholesky(C)
    u = stats.norm.cdf(np.random.default_rng(11).standard_normal((n_sims, k)) @ L.T)
    return (u < np.array(probs)).all(axis=1).mean()
```

Verified, two legs at 55% each:

| Assumption | Joint probability |
|---|---|
| Independent (naive product) | 30.3% |
| Correlation +0.35 | 35.8% |
| Correlation −0.35 | 24.6% |

An 11-point swing on the same two legs. **Correlation sign guide `[approx]`:**

| Combination | Sign |
|---|---|
| QB passing yards + his WR receiving yards | Strong positive |
| Team total over + that team's RB rushing yards | Positive |
| Game total over + both teams' skill props over | Positive |
| Team A moneyline + Team B player props over | Negative (game script) |
| Favorite covering big + opposing RB rushing yards | Negative |
| Two different games | Independent |

Books price same-game parlays *with* the correlation already accounted for, and add heavy hold on
top (15–30%). The honest summary: SGPs are the worst-priced product on the board, and the fact
that you can now model the correlation does not make them a good bet; it mostly lets you see how
bad the price is. **Do not report an SGP as +EV without explicitly modeling correlation, and treat
any apparent SGP edge as a modeling error until proven otherwise.**

What the copula does and does not establish:

- `correlated_parlay` validates the matrix (square, symmetric, unit diagonal, entries in [−1, 1],
  positive semidefinite). Cholesky alone accepted `4 × identity`, which moved two independent 80%
  legs from a 64% joint to 44%.
- The matrix is a **latent Gaussian** correlation, not the correlation of leg hits or raw yards.
  A sign from the table above is a story, not an estimate. `return_details=True` reports the Monte
  Carlo standard error and each leg's recovered marginal; check how the joint price moves across
  plausible correlations before trusting any one value.
- Leg pushes and voids change the parlay's settlement (books differ: a pushed leg usually drops
  out). Price singles first. The Track A evaluator treats every parlay as diagnostic until a joint
  model has been validated against observed outcomes.

---

## 7. Calibration without a database

You no longer have an outcome-ingestion pipeline, so calibration has to be done two ways.

### 7.1 Against the market, every single time

The market is a comparison baseline, not an outcome-based calibration set. Compute your probability,
compute the devigged market probability, and investigate the difference. Section 5 of KBA 01 has
the divergence guidance. Then
**shrink**:

```python
def shrink_to_market(p_model, p_market, w=0.30):
    return w * p_model + (1 - w) * p_market
```

`w` is the model weight relative to the contemporaneous market. **0.15 to 0.35 is this project's
conservative policy range**, not a fitted guarantee of accuracy. Default to 0.25 and explain any
alternative before inspecting whether it produces BET. Do not change it to force picks. Evaluate
future policy changes against held-out chronological outcomes and actual prices; agreement with
the market alone does not prove calibration. Shrinkage affects model value, not which ideas the
analyst is permitted to investigate or recommend.

### 7.2 Against outcomes, if you keep a log

A CSV is enough; no database, no pipeline. But it must hold what a devigged comparison needs:
**both sides' prices**, the line (it moves), the book and the quote time, at the bet and at the
close, plus the probability basis and the settlement. `Evaluation.log_row()` produces exactly these
columns (`track_a_evaluator.LOG_COLUMNS`); fill the closing fields and the result after the game.

```csv
evaluated_at,status,game_id,market,selection,line,book,odds,other_side_odds,quote_time,probability_basis,p_model_win,p_model_push,p_model_loss,p_fair,p_shrunk,shrink_weight,edge,ev_per_unit,model,model_status,reasons,stake_units,closing_line,closing_odds,closing_other_side_odds,result
```

A log with only the chosen side's odds cannot be devigged, and a closing price at a different line
is not the same bet. Record a push or void as such (`P`/`V`) and drop it before binary scoring.

From 50+ settled rows:

```python
brier_model  = brier(p_model_given_settled, outcomes)   # same games, pushes excluded
brier_market = brier(p_close_fair, outcomes)            # devigged closing price, same games
clv          = np.mean(p_close_fair - p_taken_fair)     # devigged, same line; positive beats the close
```

Compare the model with the **market on the same games**, with its sampling uncertainty; beating the
0.25 coin-flip Brier is not evidence of skill, because the market beats it too. `brier`, `log_loss`
and `calibration_table` reject misaligned shapes and non-binary outcomes instead of broadcasting.

and a calibration table:

| Predicted bucket | N | Mean predicted | Actual hit rate | Gap |
|---|---|---|---|---|
| 0.50–0.60 | 22 | 0.548 | 0.545 | +0.003 |
| 0.60–0.70 | 15 | 0.641 | 0.533 | +0.108 |

A consistent positive gap means you are overconfident and should increase the shrinkage weight
toward the market. This is the entire calibration loop, and it costs you one row per bet.

**Baseline for interpretation `[firm]`:** a Brier score of 0.25 is what you get by predicting 50%
on everything. If your Brier is not comfortably below that, your model is adding nothing. Being below
it is necessary, not sufficient: the relevant baseline is the devigged market on the same games.

---

## 8. Sample size and variance expectations

Verified with simulation `[firm]`:

| True edge | Bets needed for 95% confidence |
|---|---|
| 1% | ~9,600 |
| 2% | ~2,400 |
| 3% | ~1,100 |
| 5% | ~380 |

And what a *winning* bettor's ride actually looks like — 4% edge, 1,000 bets, flat 1-unit staking:

| Outcome | Value |
|---|---|
| Mean profit | +40 units |
| Median worst drawdown | 22.8 units |
| 90th percentile worst drawdown | 37.1 units |
| Probability of finishing the 1,000 bets down | 8.4% |

A genuinely profitable bettor routinely goes 20+ units underwater along the way. Anyone
interpreting a 15-unit drawdown as evidence their model broke does not understand the variance
they signed up for. Conversely, a break-even bettor finishes 1,000 bets in profit about half the
time, so a winning stretch proves nothing either.

---

## 9. The mandatory sanity gate

Run this before reporting any edge:

```python
def market_anchor_check(model_margin, model_total, market_spread_home, market_total,
                        margin_tol=2.0, total_tol=3.0):
    implied = -market_spread_home       # -3.5 means home favored by 3.5
    dm, dt = model_margin - implied, model_total - market_total
    flags = []
    if abs(dm) > margin_tol: flags.append(f"margin off by {dm:+.1f}")
    if abs(dt) > total_tol:  flags.append(f"total off by {dt:+.1f}")
    return {"passed": not flags, "flags": flags}
```

The check raises on a NaN, an infinite value or a non-positive tolerance: an invalid number is an
operational error, never a passed gate (it used to return `passed=True` for NaN inputs). Run it on the
**independent** projection, and on the moments of the distribution you actually price.

**Checklist before any probability is reported** (`track_a_evaluator.evaluate()` runs every item):

1. Does the priced distribution's SD match the empirical table? (Section 1)
2. Does the independent projected margin land within ~2 points of the market's implied margin?
3. Does the independent projected total land within ~3 points of the market total?
4. Is the priced distribution centred on that projection (not silently moved by reweighting)?
5. For soccer: is the draw probability between 22% and 30%?
6. Is the market devigged from both sides of the same line at the same book, giving valid probabilities?
7. Is the line whole-numbered, and if so, does the settlement distribution carry the push?
8. Is the distribution family appropriate for the stat type and this player's role?
9. Are the price and every critical input actual and current, not assumed?

Any failure means fix the inputs, not report the edge.
