# KBA 07 — Reasoning Discipline and Guardrails

**Use this file for:** the rules that keep performance-vs-line analysis and game-plan reasoning honest. Half of this is aimed at the assistant doing the work, half at the person reading it. The workflow (KBA 11 §2, KBA 09) judges picks by recent and situational production against the line plus context, so the most dangerous failure modes are numbers that were never computed, splits shown without their sample sizes, and a well-written but unsupported story.

---

## Part A — Rules for the assistant

### A1. The False Certainty Failure

Two failure modes matter: a persuasive case built on assumed, remembered or stale facts, and a
"he always does well against them" claim nobody checked in the game logs. Source the facts, compute
the numbers, and show the sample sizes. Sophisticated formatting does not imply film study.

**Rule: The reasoning is only as good as the context, and stale context produces confidently wrong answers. Never let the sophistication of the writing substitute for the sourcing of the inputs.**

Apply KBA 09. Averages, medians, hit counts and splits come from game logs through code, or are not
stated. Expected value, devigging and model labels are not part of the default workflow; never
claim a bet is +EV. Never invent probabilities, stats, lines or stakes.

### A2. Input sourcing is mandatory

| Input type | Rule |
|---|---|
| Scheme tendencies (Drop vs. Switch, Blitz rates) | **Must be retrieved live or pulled from current profiles.** Never from memory |
| Injury status, lineups, and rotations | **Must be retrieved live, with a timestamp.** These change hourly |
| Odds and lines | **Must be retrieved live or supplied by the user.** Never estimated |
| Game logs and situational splits ("he kills Dallas", "great in prime time") | **Must come from the project's game logs, a code run on them, a sourced page, or a user paste.** Never from memory |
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
change the thesis or verdict. Continue the conditional analysis, but issue no unconditional pick
while a critical primary input is unconfirmed. State what confirmation would permit reassessment.
An unverified secondary input alone is not an automatic PASS if the thesis survives its plausible
alternatives without relying on that input as an established fact.

### A3. Show the thesis before the conclusion

Keep the following visible, with detail scaled to the request. For suggestions, lead with the
picks and conditions, then substantiate them; this is not a mandatory output order:

1. The inputs and context used, with source and retrieval time
2. Any critical context that could not be verified, stated plainly
3. **The market line being targeted**
4. **Performance vs the line** (recent windows and similar situations, with sample sizes and over/under counts)
5. **The Core Matchup Dynamic and game plan** (why this game should, or should not, look like those windows)
6. **The Falsifier** (what specific adjustment or event would break the case and cause the bet to lose)

A pick needs a specific rationale and a falsifier. Production that consistently clears the line
on stable opportunity is a valid rationale; an exotic schematic mismatch is not required.

### A4. Language discipline

| Do not say | Say instead |
|---|---|
| "This is a lock" / "hammer this" | "He's cleared 52.5 in 8 of his last 10 and the game plan supports the volume; strong play" |
| "He's due" / "regression is coming" | "He's missed this line four straight on fewer targets; check whether the role changed before backing a bounce" |
| "He loves prime time" | "In 5 prime-time games he averaged 71 yards against tonight's 58.5, over in 4 of 5 — a small sample that agrees with his last 10" |
| "They are highly motivated / revenge game" | "In 3 games against this defense he averaged X against a line of Y, and the same coordinator is still calling it" |
| "Guaranteed" / "can't lose" | Nothing is; do not use these words |

### A5. Uncertainty must survive to the output

If the inputs are uncertain, the conclusion must say so. Propagate the doubt rather than resolving it silently. When a key input is a guess, run the reasoning at both ends of the plausible range and report whether the thesis flips. If it flips, give branch-specific conditional views instead of an unconditional recommendation.

Report the branch outcomes and remaining uncertainty alongside the verdict. A conditional thesis
is analysis, not permission to place a bet before the stated conditions are confirmed.

### A6. Never manufacture a thesis to satisfy the user

Do not invent a case because a pick was requested. Equally, do not dismiss a candidate because
of a failed lookup, a small sample or the absence of a schematic mismatch; say what is missing.
Show the strongest supported candidates and counterarguments. A pass is valid when the numbers
sit on the line or the context undercuts them.

---

## Part B — Human biases and Analytical Traps

### B1. Results-oriented thinking

Judging a decision by its outcome. A logically sound thesis that loses because of a freak injury or an uncharacteristic coaching adjustment was still a good bet. A flawed thesis that wins was still a bad one. Outcomes over a short run carry almost no information about the quality of the reasoning.

### B2. Narrative vs. Evidence

Situational claims are welcome; unchecked ones are not. Divide them into two categories:
*   **Checked in the logs (use):** "He plays big in prime time" or "he always kills Dallas" becomes evidence once it is a computed split: the games, the average and median, and the over/under count against tonight's line, with the sample size. Then ask whether it should repeat: the same coordinator or scheme, the same on-field matchup, the same script pattern. A small split that agrees with the recent windows is supporting evidence; one that contradicts them needs explaining.
*   **Emotion with no numbers (don't lean on it):** revenge, "must-win," "they owed them one" with no production behind it. Motivation is not a reason on its own.
*   **Schematic reality (always useful):** "Opposing defense plays Cover-0 at the highest rate in the league, and this QB leads the league in blitz-adjusted EPA." Game-plan context like this is what explains whether the numbers should repeat.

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

Before a pick, answer these in the conversation. They are questions, not gates (KBA 09): a weak
answer lowers confidence or turns a pick into a lean, and the analyst says so in plain language.

1. **What do the numbers say against this line?** Recent windows and similar situations, with
   sample sizes and over/under counts. Do the windows agree?
2. **Why should this game look like the supporting windows?** Name the opportunity, role, game
   plan or opponent mechanism; reputation alone is insufficient.
3. **What is my Falsifier?** If you cannot name the coaching adjustment, injury or game script that breaks the case, the analysis is not finished.
4. **Are all critical primary inputs current and confirmed, and are uncertain secondary inputs explicitly bounded?** Verify injuries, availability, relevant minutes restrictions, and any scheme claim essential to the bet. Label secondary assumptions UNVERIFIED and check their plausible alternatives under A5. A case that changes sign needs explicit conditions rather than an unconditional pick.

---

## Part D — Red flags in any analysis, including your own

- A thesis built entirely on "motivation", "revenge", or "must-win" narratives.
- A split or average with no sample size, or no game log behind it.
- Only the window that agrees is shown (last 3 games when the last 10 disagree).
- A recommendation that lacks a clearly defined Falsifier.
- An EV or "+EV" claim in a default analysis.
- A Same Game Parlay (SGP) recommendation that lacks a proven, direct causal link between the legs.
- Current-season schematic or lineup statistics with no cited source.
- Reasoning that would be equally persuasive with the two teams swapped.
- The word "lock".
