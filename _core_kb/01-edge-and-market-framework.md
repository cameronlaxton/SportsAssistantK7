# KBA 01 — Edge and Market Framework

**Use this file for:** converting odds to probabilities, removing the vig, and expected-value
math. **Optional reference since 2026-12-14:** the default workflow judges picks by performance
against the line plus context (KBA 11 §2, KBA 09), not by EV. Use the devig, edge and EV sections
only when the user explicitly asks for price math. Odds conversion (§1) and typical hold (§2) stay
handy for comparing a main line with a heavily juiced alternate.

**Number confidence convention used throughout this knowledge base:**
- `[firm]` — mathematically exact or very well established; safe to rely on.
- `[approx]` — reasonable rule of thumb; use as a starting prior, refine with real data.
- `[drifts]` — era-dependent or league-dependent; verify against a current source before use.

---

## 1. Odds conversion

American odds to implied probability `[firm]`:

```
negative odds (favorite):  p = -odds / (-odds + 100)      e.g. -110 -> 0.5238
positive odds (underdog):  p =  100  / ( odds + 100)      e.g. +150 -> 0.4000
```

American to decimal `[firm]`:

```
negative:  d = 1 + 100 / -odds        -110 -> 1.9091
positive:  d = 1 + odds / 100         +150 -> 2.5000
```

Probability back to American `[firm]`:

```
p >= 0.5:  odds = -100 * p / (1 - p)
p <  0.5:  odds =  100 * (1 - p) / p
```

**Key break-even numbers `[firm]`:**

| Price | Break-even win rate |
|---|---|
| -110 | 52.38% |
| -105 | 51.22% |
| +100 | 50.00% |
| -120 | 54.55% |
| -150 | 60.00% |
| +150 | 40.00% |

At the standard -110, you must win 52.38% of the time just to break even. A bettor winning 55%
at -110 is earning about 5 cents per dollar risked, which is a strong long-run result.

---

## 2. The vig, and why raw implied probabilities lie

Add up both sides of a market and the total exceeds 100%. That excess is the bookmaker's hold.

```
-110 / -110  ->  0.5238 + 0.5238 = 1.0476   ->  4.76% overround, ~4.5% hold  [firm]
```

**Typical hold by market `[drifts]`:**

| Market | Approximate hold |
|---|---|
| NFL / NBA sides and totals, major books | 4.3 – 4.8% |
| Reduced-juice books (-105 style) | 2 – 3% |
| Player props | 6 – 12% |
| Same-game parlays | 15 – 30%+ |
| Futures / outrights (large fields) | 20 – 40% |

The hold is the single most important number for a recreational bettor, because it is the
guaranteed headwind. A 3-leg same-game parlay at 20% hold requires an enormous genuine edge on
every leg just to break even. This is why props and SGPs are where recreational money is lost
fastest even though the individual lines are softer than sides.

---

## 3. Devigging: extracting the market's true estimate

You cannot compare your probability to the raw implied probability, because the raw one includes
the vig. Remove it first. Three methods, in increasing sophistication:

**Multiplicative (proportional) — the default.** Divide each raw probability by their sum.

```python
def devig_multiplicative(raw):
    s = sum(raw)
    return [p / s for p in raw]
```

**Additive.** Subtract the excess equally across outcomes. Rarely the best choice; included
because you will see it referenced.

**Power method.** Solve for `k` such that `sum(p_i ** k) == 1`. This assumes the book applies
proportionally *more* margin to longshots than favorites, which is the empirically observed
favorite-longshot bias.

```python
from scipy import optimize
def devig_power(raw):
    k = optimize.brentq(lambda k: sum(p ** k for p in raw) - 1.0, 0.05, 20.0)
    return [p ** k for p in raw]
```

**Verified direction of the difference `[firm]`** (this is counterintuitive and frequently stated
backwards, so it was checked numerically):

| Market | Multiplicative | Power |
|---|---|---|
| -300 / +240 | 0.7183 / 0.2817 | **0.7331** / 0.2669 |
| -800 / +550 | 0.8525 / 0.1475 | **0.8766** / 0.1234 |
| -250 / +350 / +700 | 0.6729 / 0.2093 / 0.1178 | 0.6959 / 0.1977 / **0.1064** |

**Power devig assigns a HIGHER fair probability to the favorite and a LOWER one to the longshot**
than the multiplicative method. On a symmetric market (-110/-110) the two methods agree exactly.

**Practical guidance:**
- Two-way markets near even money: multiplicative is fine, the methods barely differ.
- Heavy favorites, longshots, and multi-outcome markets: the method choice matters by several
  percentage points. Prefer power (or Shin's method, which is similar in spirit and models
  insider money explicitly).
- **Never devig an incomplete market.** If the listed outcomes' raw probabilities sum to *less*
  than 1, you are usually missing outcomes (e.g. quoting 12 golfers from a 156-player field).
  Devigging that set produces nonsense. Golf and other large-field futures must be devigged against
  the entire field or not at all.
- **The sum cannot prove completeness.** Two unrelated or mismatched lines (−3 at one book, +3.5 at
  another) can exceed 100% and still not be one market; a complete fair market (+100/+100) sums to
  exactly 100% and needs no devig; promotional or mixed-book quotes can sum below 100% while still
  covering every outcome. Establish the market from its identity: same event, same line, same book,
  opposite sides. `devig()` accepts a zero-margin market, rejects an underround one unless told the
  outcomes are exhaustive (`allow_underround=True`), and rejects any result outside [0, 1] (additive
  devig can go negative on longshots).
- **"Hold" in the code is overround** (sum of implied probabilities − 1). The theoretical hold on a
  balanced book, 1 − 1/sum, is smaller (4.55% versus 4.76% at −110/−110).

---

## 4. Edge and expected value

Once you have a devigged market probability and your own probability:

```
edge = p_yours - p_market_fair

EV per unit staked = p * (decimal_odds - 1) - (1 - p)
```

Worked examples `[firm]`:

| Your p | Price | EV per $1 |
|---|---|---|
| 0.5238 | -110 | $0.000 (fair) |
| 0.55 | -110 | +$0.050 |
| 0.57 | -110 | +$0.088 |
| 0.50 | -110 | -$0.045 |

Note the asymmetry: a 2.6-point probability edge (52.38 → 55) yields 5% ROI. Edges in this game
are small. Anyone claiming 20% ROI on volume is either lying, betting into markets that will
limit them within a week, or has not run enough bets to know yet.

**Edge over the fair price is not margin over the break-even price.** On a −110/−110 market the
fair probability is 50% but the break-even is 52.38%, so a 52% estimate is a 2-point edge and still
loses 0.7 cents per dollar. A bet needs both: enough edge over the devigged market, and positive EV
at the price actually offered.

**Pushes.** When a whole-number line can push and the stake is refunded,
`EV = p_win × (decimal_odds − 1) − p_loss`. Plugging the unconditional win probability into the
binary formula above counts every push as a loss. Compare P(win | no push) with the two-way market,
which already excludes pushes.

---

## 5. The market is the strongest baseline you have

For a liquid market, the closing line is the single best publicly available probability estimate.
It aggregates every sharp opinion, every injury report, and every dollar of informed money. Any
model you or an LLM builds in a few minutes is competing against that.

**Divergence discipline:**

| Your probability vs. devigged market | Interpretation |
|---|---|
| within 1–2 points | Small disagreement; inspect price and uncertainty before claiming value. |
| 3–4 points | Possible edge; check that your inputs match reality before acting. |
| 5–8 points | Investigate the quote, role, availability and distribution; explain the gap. |
| >8 points | Deeper review with evidence. Check those inputs and sensitivity; do not automatically discard the candidate. |

Stale or wrong inputs can create a large disagreement. Check that explanation first without
assuming the market must be right. For NFL model-qualified BETs, a gap over eight points needs
`DisagreementReview`; a completed review still has to clear settlement, freshness and value checks.
The analyst may discuss and recommend a supported idea independently, without claiming computed +EV.

**Market efficiency hierarchy `[approx]`, sharpest first:**

1. NFL sides and totals (highest limits, most attention)
2. NBA sides and totals; major-league soccer 1X2
3. MLB run lines and totals; NHL sides
4. College football and basketball, high-major
5. Player props on stars in major leagues
6. Player props on role players, low-major college, niche leagues, in-game markets

Softness increases as you go down; so do the vig and the position limits. That combination is why
"the soft markets" are not the free money they appear to be.

---

## 6. Closing line value (CLV) is the real scoreboard

Whether you beat the closing line is a far better measure of skill than short-run profit, because
it converges much faster. Win-loss records over dozens of bets tell you almost nothing; CLV over
the same sample tells you a great deal.

```
You bet Team A at +150. The line closes at +130.
Your bet had positive CLV: you got a better price than the market's final estimate.
```

Track it as: your devigged probability at the price you took, versus the devigged closing
probability. Consistently positive CLV across 50+ bets is real evidence you are finding something.
Consistently negative CLV with a positive record means you have been lucky, and it will end.

To compute it later you must log **both sides' prices**, the line and the book, at the time of the
bet and at the close. The chosen side alone cannot be devigged, and a closing price at a different
line is a different bet.

---

## 7. Sample size: how long until you know anything

For an observed win rate to be 95%-confidently above break-even at -110, you need roughly
`n = (1.96 / edge)^2 * p * (1 - p)` bets. Verified numerically `[firm]`:

| True edge | Bets needed |
|---|---|
| 1% | ~9,600 |
| 2% | ~2,400 |
| 3% | ~1,100 |
| 5% | ~380 |

At two or three bets a day, a genuine 2% edge takes roughly three years to prove. This is the
central fact of the activity, and it is why a season of results, good or bad, is nearly
uninformative. It is also why CLV is worth tracking instead.

---

## 8. What this means practically

- Beating the vig is the whole game; everything else is detail.
- Line shopping is the highest-return, lowest-effort activity available. Getting -105 instead of
  -110 is worth more than most handicapping insight. Half a point on an NFL spread near key
  numbers (3 and 7) is worth several percentage points of win probability.
- The efficient assumption is "no edge" and the burden of proof is on the bet.
- Every probability you produce should be reported alongside the devigged market probability. A
  number without that comparison is decoration.
