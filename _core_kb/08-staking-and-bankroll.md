# KBA 08 — Staking and Bankroll

**Use this file for:** deciding how much to bet, and building the rules that keep the activity
bounded. Staking discipline is worth more than handicapping skill, because it is fully within your
control and its effects compound.

**Default since 2026-12-14: flat units.** Picks are judged by performance against the line and
context, without computed probabilities, so Kelly sizing (which needs an estimated edge) does not
apply by default. The Kelly sections remain as reference for when the user asks for price math.
The assistant gives stake sizes only when asked.

---

## 1. Define the bankroll first

A bankroll is a fixed amount, separated from money with a job. It is not "what's in the account
right now" and it is not topped up mid-season on a whim. Fix it, write it down, and size everything
as a percentage of it.

For recreational play the more useful frame is an **entertainment budget**: an amount you are
prepared to spend over a period, in the same category as concert tickets or a golf membership.

**What that costs, concretely `[firm]`** — betting $50 a game, three games a week, with no edge:

| Market type | Hold | Expected annual cost on $7,800 of handle |
|---|---|---|
| Sides and totals | 4.5% | ~$351 |
| Player props | 6% | ~$468 |
| Same-game parlays | 20% | ~$1,560 |

That top row is a reasonable hobby cost. The bottom row is the same activity costing four and a
half times as much for the same entertainment. **The single highest-leverage recreational decision
is which markets you play, not which side you take.**

---

## 2. Unit sizing

| Approach | Sizing | Who it's for |
|---|---|---|
| Flat betting | 1% of bankroll per bet | Default. Recommended for anyone without a validated edge |
| Conservative flat | 0.5% | Larger bankroll, or high-variance markets |
| Fractional Kelly | Quarter Kelly, capped at 2% | Only with a genuinely validated edge estimate |
| Full Kelly | Do not | Nobody, in practice — see below |

Flat betting at 1% is not a compromise. Without a well-calibrated probability estimate, it is
actually the correct choice, because Kelly sizing requires an accurate `p` and yours is not.

---

## 3. Kelly, and why you should use a quarter of it

The formula:

```
f* = (b·p − q) / b        where b = decimal odds − 1, q = 1 − p
```

**Verified simulation, betting −110 with a true 55% win rate:**

| Fraction | Stake | Geometric growth per bet |
|---|---|---|
| Quarter Kelly | 1.38% | +0.060% |
| Half Kelly | 2.75% | +0.103% |
| Full Kelly | 5.50% | +0.138% |
| 1.5× Kelly | 8.25% | +0.103% |
| 2× Kelly | 11.00% | −0.002% |
| 2.5× Kelly | 13.75% | −0.178% |

Note the shape: growth peaks at full Kelly, and **betting twice the Kelly stake produces zero
growth** despite a genuine 55% edge. Overbetting is punished far more harshly than underbetting.

**Now the part that matters, because your `p` is an estimate.** Same simulation, but you *believe*
55% while the truth is 53% — a two-point overestimate, which is well within normal error for any
model built without a validated track record:

| Fraction | Growth with a 2-point overestimate |
|---|---|
| Quarter Kelly | **+0.008%** (still positive) |
| Half Kelly | −0.002% |
| Full Kelly | **−0.073%** (negative) |
| 2× Kelly | −0.425% |

A two-point estimation error turns full Kelly from the best strategy into a losing one, while
quarter Kelly survives. **Fractional Kelly is not timidity; it is the correct response to the fact
that your probability estimate has error bars.** Quarter Kelly with a hard 2% cap is the defensible
default, and 1% flat is defensible for anyone who has not proven their calibration.

```python
def kelly(p, odds, fraction=0.25, cap=0.02):
    b = american_to_decimal(odds) - 1
    f = (b * p - (1 - p)) / b
    return max(0.0, min(f * fraction, cap))
```

---

## 4. Variance: what a winning season actually feels like

Verified simulation — a 4% edge bettor, 1,000 bets, flat 1-unit staking:

| Measure | Value |
|---|---|
| Mean profit | +40 units |
| Median worst drawdown along the way | 22.8 units |
| 90th percentile worst drawdown | 37.1 units |
| Probability of finishing the 1,000 bets in the red | 8.4% |

And a break-even bettor finishes 1,000 bets in profit roughly **half the time**.

Two conclusions follow, and they are the most practically important facts in this file:

1. A 20-unit drawdown is a normal experience for a genuinely winning bettor. It is not evidence
   that anything broke.
2. A winning stretch is not evidence that anything works.

Anyone who changes their process based on 50 or 100 bets of results is responding to noise.

---

## 5. Operating rules

These are worth more than any model.

| Rule | Why |
|---|---|
| Fixed unit size, decided in advance | Removes the in-the-moment sizing decision, which is where tilt enters |
| Never increase stakes after a loss | Chasing converts a bounded cost into an unbounded one |
| Never increase stakes after a win either | Streaks carry no information |
| Session loss limit (e.g. 3 units), then stop for the day | A hard stop that does not require willpower in the moment |
| Weekly or monthly budget cap | Keeps the entertainment framing honest |
| No bets placed while angry, drunk, or bored | Each of these predicts poor sizing more than poor selection |
| No live betting without a pre-planned reason | The fastest, highest-hold, most impulsive market there is |
| Log every bet before it settles | One row; makes calibration and CLV possible later (KBA 05 §7.2) |

**Re-sizing:** adjust the unit only on a schedule (monthly, or at a bankroll change threshold),
never mid-session and never in response to the last result.

---

## 6. When the frame slips

Recreational betting works as long as it stays an entertainment expense. The signs that it has
stopped being one are specific and worth knowing in advance:

- Betting more than the budget, or topping up the bankroll off-schedule
- Chasing losses with larger stakes
- Betting on games or leagues you have no interest in, purely for action
- Hiding the activity, or being uncomfortable stating what you have spent
- Relying on winnings for anything, or thinking about it as income
- Betting to change how you feel rather than because you want to watch the game

If those start showing up, the useful move is to stop and talk to someone about it rather than to
optimize the model. In the US, the National Council on Problem Gambling runs a 24/7 confidential
helpline at **1-800-522-4700**, and most sportsbooks have deposit limits and self-exclusion tools
built into account settings that can be set in advance, while it is an easy decision.

---

## 7. The honest summary

With no edge, expected value is negative by exactly the hold. That is the price of the
entertainment, and it is a reasonable price for sides and totals played in modest size. It is an
unreasonable price for parlays. Every rule in this file exists to keep the cost bounded and known
rather than variable and discovered later.
