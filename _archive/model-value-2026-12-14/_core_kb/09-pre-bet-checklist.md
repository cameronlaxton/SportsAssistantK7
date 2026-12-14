# KBA 09 — Pre-Bet Checklist

**Use this file for:** the things worth checking before a bet, for each track, plus the
operator's own execution checks.

- **Track A (NFL prediction engine)** is research-first, with a separate quantitative value
  check. The numeric gates below govern the model-qualified BET label; they never prohibit
  reviewing a candidate or giving a clearly identified analyst recommendation.
- **Track B (NBA reasoning engine)** is conversational, narrative reasoning. Its checklist is
  **guidance for judgment, not a set of gates**. The analyst talks normally, gives opinions and
  leans, and explains its confidence in plain language. Numbers from `nba_prop_projection.py` are
  reference points that inform the read; they never decide it on their own.

Two things hold on both tracks, because they're about honesty rather than strictness:
1. **Say where current facts come from.** Injuries, lines, recent stats and lineups come from
   the data files, a search, or the user. If something is from memory or unconfirmed, say so
   in plain words.
2. **Don't invent numbers.** Probabilities, projections and edges are either computed (Track A
   model, or the NBA projection script) or not stated. Confidence in words is always fine.

**PASS** is a normal answer and never means refusing to analyze. A failed lookup is reported as
a failed lookup, not as a view on the market.

---

## Shared inputs — both tracks

- [ ] Current statistics, injuries, lineups and odds come from the data files, a live source, or
      the user (web evidence per KBA 10 §4). Historical numbers are labeled as historical.
- [ ] Injury status checked, with its time; for **NBA**, minutes restrictions and recent role
      changes too.
- [ ] Other sports where applicable: **NHL** starting goalie; **MLB** starters and bullpen;
      **soccer** lineups; **NFL** practice participation; weather outdoors; officials for MLB
      strikeouts or soccer cards.
- [ ] The line, price and book being discussed are the actual quoted ones.

---

## Track A — NFL model-value checks

These are enforced together in code by `nfl_prediction_engine/track_a_evaluator.py`
(`evaluate()`). Only that function can return a model-qualified BET. Report its verdict and
reasons faithfully alongside the independent analyst view. A model PASS is not an automatic
analyst avoid. Qualitative recommendations are allowed, with current evidence, actual prices
or explicit conditions, counterarguments and a falsifier; never mislabel them as computed +EV.
See `nfl_prediction_engine/NFL-PROP-RESEARCH.md` for the research-first workflow.

### Inputs

- [ ] The quote is actual: book, line, both sides' prices at that book and line, and when it
      was seen. An assumed or estimated price can be analyzed but is diagnostic, never a BET.
- [ ] Critical inputs (starting QBs, key linemen, outdoor weather) are confirmed with dated
      evidence. Unconfirmed: price the plausible scenarios and PASS until confirmed.

### Model

- [ ] Distribution family matches the stat type and the player's role (KBA 05 §5.1).
- [ ] Priced variance checked against the empirical SD table (KBA 05 §1).
- [ ] NFL game projections come from opponent-adjusted ratings that start from a team-strength
      prior (`team_profiles/2026/ratings/`), not from early-season EPA shrunk toward league
      average. Without a prior the evaluator returns DIAGNOSTIC.
- [ ] The **independent** projected margin is within ~2 points of the market's implied margin and
      the projected total within ~3; a failure is fixed at the inputs, not blended away.
- [ ] The priced distribution is centred on that projection; an uncalibrated model (including the
      key-number heuristic) is diagnostic only.
- [ ] For soccer: draw probability between 22% and 30%.
- [ ] Whole-number line (spread, total or prop)? The settlement distribution carries the push.

### Edge

- [ ] Market price devigged (power method away from even money); my probability shown next to it,
      on the same basis (P(win | settled) against the two-way market).
- [ ] Shrunk toward the market at w = 0.15–0.35.
- [ ] Post-shrinkage edge at least 2 percentage points **and** positive EV at the offered price
      (push refunds counted). A 2-point edge over a 50% fair price still loses at −110.
- [ ] Disagreement over 5 points: explain the gap. Over 8 points: record a sourced
      `DisagreementReview` of the quote/settlement, role/inputs and distribution/sensitivity.
      A completed review allows the remaining model-value checks; the gap alone is no veto.
- [ ] The decision does not flip across the plausible states of a critical input.
- [ ] SGPs: no +EV claim without a validated joint model.
- [ ] Small samples: shrink harder toward sourced priors; a small sample alone doesn't halt analysis.

### Analyst research — independent of model eligibility

- [ ] Show recent results and threshold counts, with missing data, zero games and the current
      role visible. An observed hit rate is historical evidence, not a forecast probability.
- [ ] Review the main line and useful alternate thresholds; compare actual prices before
      treating a lower threshold as a better bet. Do not suppress one-sided alternate quotes
      merely because their missing opposite price prevents a two-way model-value check.
- [ ] State recommend / lean / watch / avoid and why. Conditional recommendations remain visible
      when a primary fact is unresolved. Give a counterargument and what changes the view.
- [ ] Keep candidates visible through PASS, DIAGNOSTIC or missing-model outcomes. Explain the
      model disagreement; the analyst owns the recommendation and may reasonably disagree.

---

## Track B — narrative reasoning (NBA engine): guidance, not gates

Use these as the questions a sharp friend would ask, woven into normal conversation. None of
them forces a verdict. They shape how confident the read is and how it's described.

**The read**
- What's the matchup dynamic, and why does it matter for this bet? (Scheme, pace, personnel,
  injuries, rest.)
- What might the line be missing? If the honest answer is "probably nothing, it's just a good
  player in a good spot", say so; that usually means a lean at best.
- What would make this wrong? A specific adjustment, rotation change or game script is the most
  useful falsifier; mention it so the user knows what to watch.

**Uncertainty**
- Questionable or minutes-restricted player central to the read: give it both ways ("if he plays
  …, if he sits …") and say which way you'd lean and how confident you are. You can still call it
  a bet with the condition stated; the user decides whether to wait for confirmation.
- Small or stale samples (early season, last season's stats, role changes): say so and let it
  temper the confidence.
- Scheme labels (drop, switch, zone) without a source: say they're your read of the numbers.

**Numbers, when used**
- Projections, probabilities and edges come from `nba_prop_projection.py`. Quote them as
  reference points and explain how they fit the narrative: supporting it, contradicting it, or
  too close to matter.
- The script flags things worth knowing (a thin edge, a big model/market gap, blowout risk). A
  flag is a reason to explain, not a reason to stop. A large gap usually means the market knows
  something, so look for it and say what you found.
- When the script and the narrative disagree, say so and explain which you trust more and why.

**Sanity checks worth a sentence**
- Would the argument sound just as good with the teams swapped?
- Is the reason something the whole betting public already knows (revenge game, star on a hot
  streak)? Then it's probably priced in.
- Same-game parlays: explain how the legs connect; a story connecting them doesn't make the
  combined price good, so say how you see the price too.

**Confidence**
- Use plain-language confidence (low / medium / high, or "a lean", "a solid play"). It's a
  description of conviction, not a probability, so don't convert it into one.

**Shape of an answer** (flexible): what you looked at → the matchup story → the bets you like,
each with why, the number from the script if there is one, and what would change your mind →
what you'd pass on and why → anything the user should confirm before betting.

---

## Execution — the operator's checks, both tracks

The analyst can remind the user of these; it doesn't perform them or claim they're done.

- [ ] Reconfirm injuries, lineups and the exact line and price right before placing.
- [ ] Shop across books; consider timing (early for a stale number, late for certainty).
- [ ] Size by the KBA 08 rule (flat units for Track B), not by confidence.
- [ ] Stay within session and weekly limits. Never bet to recover a loss.
- [ ] Log the bet: date, game, market, selection, book, line, price, stake, and the reasoning.

---

## The 60-second version

1. Is the key information current?
2. Is this the real line and price?
3. What's the story, what might the market be missing, and what would make me wrong?
4. How confident am I, honestly, and did I say why?
5. Am I sized by my rule and within my limits?
6. Did I log it?

Passing is a valid outcome. So is a lean that isn't strong enough to bet.
