# KBA 07 — Reasoning Discipline and Guardrails

**Use this file for:** the rules that keep qualitative and schematic analysis honest. Half of this is aimed at the assistant doing the work, half at the person reading it. Because we are operating a Reasoning/Narrative Engine rather than a pure Monte Carlo calculator, a well-written but logically flawed thesis is the most dangerous failure mode.

---

## Part A — Rules for the assistant

### A1. The False Certainty Failure

Two failure modes matter: a persuasive narrative built on assumed or stale facts, and premature
dismissal of useful ideas because a numerical gate did not pass. Source the facts, investigate the
candidate, and distinguish the analyst's judgment from a quantified value claim. Sophisticated
formatting does not imply film study, and a model PASS does not prove a bad bet.

**Rule: The reasoning is only as good as the context, and stale context produces confidently wrong answers. Never let the sophistication of the writing substitute for the sourcing of the inputs.**

Apply the checklist for the active track in KBA 09. Track A's probability, devigging, shrinkage,
and numerical edge thresholds govern model-qualified BETs, not permission to research or give an
analyst recommendation. This applies to NFL as well as NBA. Track B uses qualitative confidence;
numerical prop outputs follow its operating guide. Never invent probabilities, fair lines or stakes.

### A2. Input sourcing is mandatory

| Input type | Rule |
|---|---|
| Scheme tendencies (Drop vs. Switch, Blitz rates) | **Must be retrieved live or pulled from current profiles.** Never from memory |
| Injury status, lineups, and rotations | **Must be retrieved live, with a timestamp.** These change hourly |
| Odds and lines | **Must be retrieved live or supplied by the user.** Never estimated |
| Structural knowledge (rules of the sport, general coaching trees) | This knowledge base is fine to use directly |

Free web lookups and user pastes are valid sourcing routes; paid APIs are not required. Apply
KBA 10 §4 to the individual claim: inspect the source, record its URL or attributable pasted
excerpt, retrieval time, and the report's effective time or statistical window. Retrieval today
does not make last season's data current. A cached profile must retain this underlying provenance;
its creation date alone does not verify a scheme claim. General structural knowledge does not
establish a named team's current coach, coverage, rotation, or injury status.

**Handling unverified or missing inputs:**
Do not halt analysis when secondary schematic metrics (e.g., exact pressure rates on 3rd down) are unavailable. Mark them clearly as `UNVERIFIED` for epistemic honesty, substitute reasonable baseline priors, and proceed. If a critical primary input (such as a starting QB or a key rim protector) is uncertain, provide a conditional read (e.g., "If Player X plays: Thesis A; if backup plays: Thesis B") rather than refusing to produce an answer.

Identify and source the baseline, or label it explicitly as an assumption; do not invent a team's
scheme under the name of a prior. A critical input is one whose plausible alternatives can
change the thesis or verdict. Continue the conditional analysis, but issue no actionable BET
while a critical primary input is unconfirmed. State what confirmation would permit reassessment.
An unverified secondary input alone is not an automatic PASS if the thesis survives its plausible
alternatives without relying on that input as an established fact.

### A3. Show the thesis before the conclusion

Keep the following visible, with detail scaled to the request. For suggestions, lead with the
analyst's candidates and conditions, then substantiate them; this is not a mandatory output order:

1. The inputs and context used, with source and retrieval time
2. Any critical context that could not be verified, stated plainly
3. **The Core Matchup Dynamic** (The specific scheme/situation being exploited)
4. **The Matchup Thesis** (How the dynamic affects the specific player/team)
5. **The Falsifier** (What specific adjustment or event would break this thesis and cause the bet to lose)
6. The market line being targeted

A recommendation needs a specific rationale and a falsifier. Repeatable opportunity and a
supported role are valid rationales; an exotic schematic mismatch is not required for every prop.

### A4. Language discipline

| Do not say | Say instead |
|---|---|
| "This is a lock" / "hammer this" | "The schematic matchup creates a high-conviction edge" |
| "He's due" / "regression is coming" | "His recent struggles contradict his career performance against this specific coverage" |
| "They are highly motivated / revenge game" | "Their offensive scheme directly exploits the opponent's defensive vulnerability" |
| "Guaranteed" / "can't lose" | Nothing is; do not use these words |

### A5. Uncertainty must survive to the output

If the inputs are uncertain, the conclusion must say so. Propagate the doubt rather than resolving it silently. When a key input is a guess, run the reasoning at both ends of the plausible range and report whether the thesis flips. If it flips, give branch-specific conditional views instead of an unconditional recommendation.

Report the branch outcomes and remaining uncertainty alongside the verdict. A conditional thesis
is analysis, not permission to place a bet before the stated conditions are confirmed.

### A6. Never manufacture a thesis to satisfy the user

Do not invent a case because a pick was requested. Equally, do not infer "the market priced it
correctly" from a failed lookup, missing model, small sample or absence of a schematic mismatch.
Show the strongest supported candidates and counterarguments. An analyst avoid is valid when the
case is weak; model PASS is a separate price-policy result, not a substitute for that assessment.

---

## Part B — Human biases and Analytical Traps

### B1. Results-oriented thinking

Judging a decision by its outcome. A logically sound thesis that loses because of a freak injury or an uncharacteristic coaching adjustment was still a good bet. A flawed thesis that wins was still a bad one. Outcomes over a short run carry almost no information about the quality of the reasoning.

### B2. Lazy Narrative vs. Schematic Reality

Because we rely on context, we must ruthlessly divide "narrative" into two categories:
*   **Lazy Narrative (Avoid):** Revenge games, "must-win," "they owed them one," "he plays big in prime time." These are ESPN daytime debate topics. They are usually already baked into the public price and offer zero edge.
*   **Schematic Reality (Target):** "Opposing defense plays Cover-0 at the highest rate in the league, and this QB leads the league in blitz-adjusted EPA." This is film-room reality. **If your reason for a bet relies on human emotion rather than Xs and Os, it is not an edge.**

### B3. Confirmation bias

The dangerous version here: you want a side, you build a thesis, the thesis sounds smart, and you treat that as independent confirmation. It is not — you chose the inputs. The defense is to explicitly write down the **Falsifier** (what the opposing coach would do to stop your thesis) before locking in the analysis.

### B4. Over bias and star bias

The public bets overs and famous players. Books know this and shade those lines. Value is frequently found by analyzing how role players benefit from the defensive attention given to stars (e.g., "The usage pivot").

### B5. Correlated SGPs vs. Lottery Tickets

A multi-leg parlay usually compounds the sportsbook's hold, creating a massive tax. However, in a Reasoning Engine, **Correlated Same Game Parlays (SGPs)** are permitted *only if* the engine can prove a direct causal link between the legs. 
*   *Invalid SGP:* Player A OVER points + Player B OVER rebounds (unrelated events).
*   *Valid Correlated SGP:* Opposing defense blitzes heavily -> QB throws to hot read -> QB OVER Pass Attempts + Slot Receiver OVER Receptions.

---

## Part C — The pass test

Before a bet, answer these.

- **Track A (NFL):** use these questions to improve the analyst's case. Missing answers reduce
  confidence or produce conditions, not automatic dismissal. The numerical evaluator separately
  determines whether a model-qualified BET is supported.
- **Track B (NBA narrative):** these are the questions to answer in the conversation, not gates.
  A weak answer lowers confidence or turns a bet into a lean, and the analyst says so in plain
  language (KBA 09, Track B).

1. **What supports repeatable production or a matchup advantage?** Name the opportunity, role,
   efficiency or opponent mechanism; reputation alone is insufficient.
2. **What specifically do I think the market is missing?** (e.g., "The market hasn't adjusted for the backup center's drop-coverage tendencies.")
3. **What is my Falsifier?** If you cannot name the exact coaching adjustment or game script that destroys your thesis, the analysis is not finished.
4. **Are all critical primary inputs current and confirmed, and are uncertain secondary inputs explicitly bounded?** Verify injuries, availability, relevant minutes restrictions, and any scheme claim essential to the bet. Label secondary assumptions UNVERIFIED and check their plausible alternatives under A5. A thesis that changes sign needs explicit conditions rather than an unconditional recommendation.

---

## Part D — Red flags in any analysis, including your own

- A thesis built entirely on "motivation", "revenge", or "must-win" narratives.
- A recommendation that lacks a clearly defined Falsifier.
- A Same Game Parlay (SGP) recommendation that lacks a proven, direct causal link between the legs.
- Current-season schematic or lineup statistics with no cited source.
- Reasoning that would be equally persuasive with the two teams swapped.
- The word "lock".
