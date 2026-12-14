# NFL engine: separate logical and architectural review

Reviewed October 6, 2026. This report is independent of the NBA review. It evaluates the NFL code and profiles against Track A, KBA 01/02/03/05/06/07/09, and KBA 11's Track A/universal rules. The previous corrections separating NBA qualitative rules from quantitative checks are not reopened. Free web evidence and user pastes remain valid under KBA 10; none of the fixes requires a paid API.

## 1. Verdict

**Keep the calculation library and the source-capture work, but do not treat the current collection as an enforced betting engine.** The implemented architecture is a profile-maintenance/conversion workflow plus callable mathematical helpers and dated matchup scripts. There is no common decision boundary ensuring that current evidence, a coherent settlement model, market checks, uncertainty and staking eligibility all pass together. The most serious concrete defects are lossy profile conversion, inconsistent prop settlement, and a sanity check that passes NaN. The new NFL key-number distribution is internally coherent across lines, but its location/scale inputs are not its resulting mean/SD and its documented lack of calibration needs an operative restriction on betting use. These can be addressed with targeted schema, settlement and orchestration changes; an architecture rewrite is unnecessary.

Validation performed:

- **162 existing tests passed**, including the 38 profile-conversion cases.
- **32 standalone toolkit self-checks passed.** These include shared non-NFL examples; they are implementation checks, not NFL calibration evidence.
- The read-only Week 5 source audit passed: **32 teams, 64 games, 148 captured sources, 33 archived files**, with the existing missing-charting and stale-report qualifications preserved.
- Additional offline counterexamples are preserved in [review_probes.py][probes], with their [captured results][probe-results]. They reproduce the numerical and conversion defects below despite the passing suite. Validation used Python 3.12, NumPy 2.5.3, SciPy 1.18.1, Pydantic 2.13.5 and pytest 9.1.1 in an isolated temporary dependency folder, removed after validation.
- No live roster, coach, trade or injury claim was challenged from memory. Dated historical scripts were inspected as historical examples, not presented as current-game forecasts. No engine code, active profiles or shared KB rules were changed for this review.

## 2. Findings, ranked by severity

### 1. Required checks are optional calls, not an enforceable decision path

- **Severity:** blocker for an actionable engine; not a reason to discard the low-level library.
- **Location:** [sports_sim/__init__.py][exports]; [sanity.py][sanity] `market_anchor_check()`; [staking.py][staking] `kelly()`; [KBA 05][kba05] §0/§9; [KBA 09][kba09] Track A/shared inputs; [September 24 props script][legacyprops].
- **Problem:** Any caller can produce probabilities, EV and Kelly stakes without demonstrating current inputs, an acceptable model, completed market checks, or a supported verdict.
- **Failure scenario:** The September 24 prop script explicitly prices a Penix line with “odds UNVERIFIED, -110 assumed” and sends that assumed price through devigging, shrinkage, EV and Kelly. It labels the assumption, but the functions cannot distinguish a diagnostic exercise from an eligible wager. Likewise, knowing a market comparison failed does not prevent the next function call.
- **Fix:** Add a thin common evaluator around the existing helpers. Require a game/market identity, evidence/assumption references, source/effective times, current critical status, model eligibility, settlement probabilities, anchor/uncertainty results, and actual quote before returning an actionable verdict. Keep diagnostic calculations available, but explicitly ineligible for staking. Preserve PASS reasons and operational errors separately. Route manual-chat output through this same record/checklist rather than trusting the LLM to remember every step.
- **Confidence:** verified — the exported helpers have no shared result type or enforced gate; the assumed-price path exists in the script.

### 2. A two-point edge against the fair market need not beat the actual price

- **Severity:** major
- **Location:** [KBA 09][kba09] Track A Edge; [KBA 11][kba11] Track A rule 4; [odds.py][odds] `ev_per_unit()`; [September 20 market audit][marketaudit] `minimum_post`.
- **Problem:** The minimum edge rule is not sufficient unless positive post-shrinkage EV at the executable price is also required.
- **Failure scenario:** A symmetric -110 market devigs to 50%. A post-shrinkage estimate of 52% meets the stated two-percentage-point minimum, yet returns **−0.00727 units per unit staked** at -110. A verdict driven only by the edge threshold can say BET while Kelly returns zero.
- **Fix:** Require both the configured fair-market edge threshold and strictly positive settlement-aware EV at the actual offered quote, alongside all other gates. The September 20 audit already checks both concepts; promote that policy into the common evaluator and checklist. Be precise that “edge versus fair market” and “margin above break-even” are different quantities.
- **Confidence:** verified numerically. This is a remaining Track A rule gap, separate from the resolved NBA checklist conflict.

### 3. Conversion labels typography as verification and discards source provenance

- **Severity:** major
- **Location:** [convert_profile.py][converter] `strip_links()` (line 86), `_classify_bold()` (114), `parse_bullet()` (224), `convert()` (567); [schema_validator.py][schema] `Metric` (52) and `SnapshotMeta` (182).
- **Problem:** A numeric bold token defaults to `verified=True` while links, per-field source identity and machine-readable evidence times are lost.
- **Failure scenario:** `**EPA:** **0.33** (UNVERIFIED estimate)` becomes a verified metric with value 0.33 and no unverified tag. The converter removes the actual passing-source URL from all 32 converted profiles. The JSON's profile-level snapshot prose cannot tell a consumer that one specific pressure metric is Weeks 1–3 while another metric is Weeks 1–4.
- **Fix:** Distinguish parsed, source-supported, derived and assumed values. Preserve source links, raw supporting text, provider/window/denominator and source-capture references on each factual field; default extraction alone to an unassessed status. Propagate qualifiers attached to a value, not just bold tokens beginning with UNVERIFIED. Store unresolved numeric estimates as explicitly typed assumptions if needed, not verified observations.
- **Confidence:** verified from current conversion output and a minimal probe. This does not allege the saved primary sources are false; it shows that their provenance does not survive conversion.

### 4. The weapons schema drops role warnings and conflates route share with route count

- **Severity:** major
- **Location:** [convert_profile.py][converter] `extract_weapons_from_table()` (324); [schema_validator.py][schema] `WeaponUsage` (127); [Colts profile][colts] §4; [conversion tests][profiletests] `test_all_active_profiles_against_markdown()`.
- **Problem:** A broad “route” header match treats a percentage column as a count, while the status/role column and other useful table fields are ignored.
- **Failure scenario:** The current Colts table includes 130/127/29 provider routes and a warning that Alec Pierce's current depth-chart role is UNVERIFIED. Converted rows retain none of those details: all have `routes=None` and just `note="UNVERIFIED"`. Across all active profiles, **all 118 weapon rows lose typed route counts**. If a Route Share cell is later populated with 80%, the parser emits `routes=80`, ignoring “100 provider routes; OUT” in the status column.
- **Fix:** Match exact normalized headers and give route share, route count, position, explosive receptions, current status and role notes separate fields. Preserve the raw table row and qualifiers. Extract provider-route counts from the labeled note only when unambiguous and retain provider eligibility caveats. Change the test that currently asserts all routes are absent to verify the intended distinctions.
- **Confidence:** verified with active profiles and a populated-route-share fixture.

### 5. Generic numeric parsing corrupts the typed meaning of profile metrics

- **Severity:** major
- **Location:** [convert_profile.py][converter] `_extract_context()` (98), `_classify_bold()` (114), `parse_bold_tokens()` (179); [schema_validator.py][schema] `Metric`; [Colts profile][colts] §§1–3.
- **Problem:** Searching for the first number inside arbitrary bold text cannot reliably recover metric identity, rank, unit or categorical meaning.
- **Failure scenario:** Every one of the 32 current profiles converts a `3-4`/`4-3` front into a verified number. The Colts' `4-3` becomes `value=4`, `unit="-3"`. A value such as `-0.09 (T-21/32)` keeps the rank in the unit field and leaves `rank=None`; there are **zero typed metric ranks** across the converted profiles. Splitting context on decimal points also produces names such as `02 (T-24/32) | EPA/pass allowed`.
- **Fix:** Define canonical metric keys and parse the known metric grammar: value, optional percentage/unit, optional tied rank. Treat personnel/front names as categories. Reset context at table/pipe delimiters and never treat the decimal separator inside a prior value as a clause boundary. Retain unparsed text with a warning rather than presenting an incorrect typed field.
- **Confidence:** verified on all 32 current conversions. Raw text preservation makes recovery possible, but downstream typed consumers cannot safely rely on the present fields.

### 6. Prop settlement shifts probability into the wrong outcome

- **Severity:** major
- **Location:** [props.py][props] `prop_over_under_push()` (70); matching function in [sim_toolkit.py][standalone]; [toolkit tests][mathtests] `TestLognormalProps` and `TestNegativeBinomialProps`.
- **Problem:** The non-Poisson path adds 0.5 to the line regardless of its type, then sets continuous-model push mass to zero.
- **Failure scenario:** With mean 50, SD 15 and a whole line of 50, the Normal path returns **48.6704% over, 0% push, 51.3296% under**. That is neither the continuous model (50/0/50) nor a rounded integer approximation (48.6704/2.6591/48.6704). The function's name suggests whole lines, but it accepts fractional lines silently: with negative-binomial mean 6, SD 3, line 6.5, it returns **27.9337% over instead of 39.1490%**, moving the entire **11.2153% mass at 7** to under.
- **Fix:** Specify integer-stat settlement explicitly. For discrete distributions use strict `P(X>line)`, exact integer push mass, and strict `P(X<line)` directly. For rounded continuous approximations use both continuity boundaries and their intervening push mass; for a genuinely continuous variable use the unshifted line and zero push. Reject unsupported line/model combinations rather than silently accepting them. Apply the same correction to both toolkit copies.
- **Confidence:** verified numerically; both implementations reproduce the issue. The distribution definitions are consistent with [SciPy's negative-binomial reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.nbinom.html).

### 7. Invalid numeric inputs can pass the sanity gate or reach staking

- **Severity:** major
- **Location:** [sanity.py][sanity] `market_anchor_check()` (8); [calibration.py][calibration] `shrink_to_market()` (43); [staking.py][staking] `kelly()` (10); [game_models.py][games] `normal_game()` (53); [schema_validator.py][schema] metric/QB/weapon/profile models.
- **Problem:** The newer NFL functions validate finiteness, but several shared calculation and profile boundaries accept invalid values or silently replace them.
- **Failure scenario:** `market_anchor_check(NaN, NaN, -3, 44)` returns **passed=True with no flags**. Weight 2 blends 0.8 and 0.5 into probability 1.1; `kelly(2, -110)` returns the 2% cap. A requested SD of zero silently becomes 13.5 because of `sd or default`. A profile with no sections is valid; a generic metric can hold NaN and a rank can be 33/32.
- **Fix:** Validate finite means, positive widths, probability ranges, meaningful odds, admissible weights and nonnegative stake controls at public boundaries. Use `is None` for defaults. Distinguish a permissive extraction object from a pricing-ready profile requiring semantic completeness and appropriate bounds. Invalid numerical states must produce an operational error, never a passed gate.
- **Confidence:** verified with direct probes. No claim is made that current saved profile values contain NaN.

### 8. Push-aware probabilities do not compose safely with binary EV and Kelly helpers

- **Severity:** major
- **Location:** [game_models.py][games] `nfl_spread_cover_prob()` (151); [odds.py][odds] `ev_per_unit()` (53); [staking.py][staking] `kelly()`; [NFL-MODELS.md][models], push handling.
- **Problem:** The new spread result distinguishes win/push/loss, but downstream interfaces accept an unlabeled scalar probability and assume all nonwins are losses.
- **Failure scenario:** With win=0.48, push=0.10, loss=0.42 at -110, true EV is **+0.01636** per unit. Passing `p_cover=0.48` to `ev_per_unit()` gives **−0.08364** and Kelly gives zero. Using the settled-bet conditional probability gives the appropriate Kelly fraction, but conditional EV must still be scaled by settlement probability to express profit per original wager.
- **Fix:** Make the evaluator consume a typed settlement distribution and calculate `p_win * profit - p_loss`. Expose explicit binary/conditional helpers only with clearly stated probability bases. Handle voids and book-specific parlay push reductions at the wager layer. The existing explanation in NFL-MODELS.md is correct; make misuse difficult in the API rather than relying solely on callers reading it.
- **Confidence:** verified as an integration hazard, not an error in the documented binary formula when given its intended inputs.

### 9. The key-number model changes the moments the caller thinks it anchored

- **Severity:** major
- **Location:** [game_models.py][games] `nfl_spread_cover_prob()` (151); [NFL-MODELS.md][models], key-number model; [toolkit tests][mathtests] `TestNFLKeyNumbers`; [KBA 05][kba05] variance/anchor checks.
- **Problem:** Reweighting and normalizing integer margins changes the distribution's mean and SD, while the interface returns neither actual moment nor a calibration/eligibility status.
- **Failure scenario:** Input location 7 and SD 13.5 produces actual mean **5.9249** and SD **12.5977**; location 0 produces SD **12.3323**. A caller can pass an anchor check using “projected margin 7,” then price a distribution centered materially elsewhere. Fixed absolute-margin frequencies are still illustrative priors, not a fit to held-out matchup outcomes.
- **Fix:** Return actual moments, model version and uncalibrated status. Either solve the underlying location/scale to preserve the intended moments, or rename the inputs as latent parameters and run anchor/variance checks on resulting moments. Keep this model diagnostic until its conditional distribution is evaluated on historical held-out data from free sources. Do not interpret sum-to-one and monotonicity tests as calibration.
- **Confidence:** verified; the documentation already discloses potential moment shifts. The remaining issue is the composable contract and betting eligibility, not an undisclosed arithmetic failure.

### 10. Re-anchoring can conceal an unresolved independent-model failure

- **Severity:** major
- **Location:** [September 24 game script][legacygame], `anchor independent`, `REANCHORED`, `normal_bias` and probability shrinkage; [KBA 05][kba05] §0/§9; [NFL-MODELS.md][models], illustrative defaults.
- **Problem:** Mechanically moving a forecast toward the market and then passing the same market check does not establish that the original input disagreement was resolved.
- **Failure scenario:** The historical script prints a failed independent check, blends its score centers 70–85% toward the market, checks again, adds a market-derived moneyline offset and then shrinks probabilities again. The displayed pass is largely constructed by the transformations, and nominal 30% probability weight no longer describes independent model contribution. An ad hoc `PUSH7` branch further uses a separate distribution and bypasses the otherwise applied shrinkage.
- **Fix:** Preserve the independent failure and its resolution/disposition in the evaluation record. Pick and document one market-blending policy, with a clearly separated diagnostic baseline and independent forecast. If disagreement has not been investigated, issue PASS rather than treating numerical convergence as validation. Label/archive the dated scripts as diagnostics and route future analyses through the shared evaluator and settlement model.
- **Confidence:** verified for this historical script; no current automated BET output is alleged.

### 11. The football prop instructions contain a dimensional error and a distribution conflict

- **Severity:** major
- **Location:** [KBA 06][kba06] §3 NFL Receiving yards; [KBA 05][kba05] §5.1–5.3; [props.py][props] `prop_over()`.
- **Problem:** One NFL recipe omits catch probability, while a blanket yardage instruction contradicts the passing-yards recommendation.
- **Failure scenario:** The NFL table says receiving yards are targets × yards per reception: eight targets at 15 yards/reception becomes 120 expected yards rather than 72 if catch probability is 60%. KBA 05 correctly includes catch rate in §5.2, but §5.1 says to use lognormal for any yardage prop even though its table, KBA 06 and the code describe passing yards as Normal.
- **Fix:** State receiving yards as targets × catch probability × yards per reception, or targets × yards per target. Narrow the lognormal guidance to an appropriate positive-yardage approximation and make distribution choice depend on observed support, zero/negative outcomes, role and game-log residuals. A one-size lognormal cannot represent a zero-output atom or negative rushing/receiving yardage; passing yards may warrant a different model or role mixture.
- **Confidence:** verified from the conflicting formulas and distribution support. The appropriate replacement family for a particular player is not established by this review.

### 12. Uncertainty and opponent adjustment remain prose rather than modeled inputs

- **Severity:** major
- **Location:** [game_models.py][games] `nfl_projection()` (90); [NFL foundations][foundations] §§0–2; [NFL-MODELS.md][models]; [profile guide][guide] §2D/§5; [Colts profile][colts] §5.
- **Problem:** Scalar EPA inputs and fixed weights/widths do not preserve sample, personnel, provider, schedule adjustment or conditional uncertainty on their way to probabilities.
- **Failure scenario:** A four-game unadjusted team average and a QB-confirmed mature estimate have the same shape at the model boundary; changing a questionable starter changes a prose caveat but need not change the mean or variance. A neutral-site flag in the profile has no automatic connection to `hfa=0`. The profile guide says missing inputs must never block a projection, while its schedule says run only if all gates pass, leaving critical-versus-secondary treatment to the caller.
- **Fix:** Keep the projection helper, but require the evaluator to carry named priors, effective sample windows, opponent-adjustment status, venue and explicit availability scenarios. Run plausible critical scenarios separately, disclose whether the decision flips, and block an actionable BET until critical facts are confirmed under KBA 07/09. Secondary missing data can use labeled free-source baselines. Separate uncertainty in the estimated mean from ordinary game variance; do not arbitrarily widen an SD and call it resolved. Reconcile the guide's wording around analysis versus betting eligibility.
- **Confidence:** verified architectural omission; predictive accuracy of the illustrative EPA formula is unestablished, as the documentation already admits.

### 13. The parlay model can silently change leg probabilities

- **Severity:** major
- **Location:** [parlays.py][parlays] `correlated_parlay()` (13); [KBA 05][kba05] §6; [KBA 09][kba09], quantitative SGP condition.
- **Problem:** Cholesky decomposition alone does not validate a correlation matrix or establish that a chosen correlation matches observed leg dependence.
- **Failure scenario:** Passing `diag(4,4)` is accepted and changes two requested independent 80% legs from intended joint probability 64% to simulated **44.04%**. An asymmetric matrix may also have its upper/lower disagreement ignored by the decomposition. Even a valid matrix expresses latent Gaussian correlation, which is not automatically a measured Pearson correlation of binary hits or raw yards.
- **Fix:** Validate shape, symmetry, unit diagonal, admissible entries, positive semidefiniteness, finite probabilities and simulation count. Require provenance/estimation for latent dependence, return Monte Carlo uncertainty, and test marginal recovery and dependence sensitivity. Mark assumed-correlation SGP prices diagnostic; account separately for push/void settlement. A causal football story alone is not a calibrated joint model.
- **Confidence:** verified for invalid-matrix acceptance and marginal distortion; adequacy of any specific valid copula for NFL props requires empirical checking.

### 14. “Immutable” source captures can be overwritten or reused after fetch failure

- **Severity:** major
- **Location:** [fetch_week5_sources.py][fetch] `fetch()`/manifest update; [build_week5_refresh.py][build] `read()`/`main()`; [audit_week5_profiles.py][audit] manifest loop; [apply_week5_refresh.py][apply] `main()` (260); [convert_profile.py][converter] `main()` (638).
- **Problem:** Capture and publication use fixed filenames and independent writes, without a single validated immutable snapshot or atomic release of matching Markdown and JSON.
- **Failure scenario:** A same-date re-fetch replaces the old source and manifest in place. If re-fetch fails, the old body remains but the manifest now records an error; the builder still reads the old filename, and the audit skips error entries in its hash loop. A conversion failure leaves yesterday's adjacent JSON in place while the Markdown has been refreshed. An interrupted multi-file publication can expose a mixed set of profiles.
- **Fix:** Give capture batches unique IDs or content-addressed paths, validate required sources/status/hashes before building, and make last-known-good reuse an explicit dated fallback. Render/audit a complete new snapshot before switching an active manifest. Bind generated JSON to the source Markdown hash and converter version; do not leave a stale JSON file looking current after failed conversion. Preserve the existing archive/checksum work.
- **Confidence:** verified control-flow paths; the current Week 5 audit passes, so no present corrupted snapshot is alleged.

### 15. Hypothesis scoring tests a selected EPA sign, not the full mechanism

- **Severity:** major
- **Location:** [apply_week5_refresh.py][apply] `BEST`/`WORST`/`THRESHOLDS` (25–51), `scorecard()` (106), generated §5 (250–255); [Colts profile][colts] §0; [profile guide][guide] §2C.
- **Problem:** Categorical “Confirmed/Falsified” labels are assigned from one selected directional EPA component even when the original causal mechanism or named provider series remains untested.
- **Failure scenario:** The Colts' historical quick-release-versus-blitz hypothesis is labeled Falsified because observed nflverse dropback EPA is negative; the next sentence correctly admits that charting, availability and causal attribution are not established. Elsewhere the future lever is mechanically selected by the larger raw sum of offensive and opponent-allowed pass/rush EPA, without separate pass/rush baselines, and its “falsifier” is a generic zero cutoff. That tests a directional outcome, not necessarily the claimed relative opportunity.
- **Fix:** Store the prior hypothesis, observable, provider definition, direction, threshold and minimum sample together before the game. Report “directional component supported/contradicted” separately from mechanism/falsifier status, using Inconclusive when the latter is unavailable. Compare pass/rush opportunities relative to compatible baselines before selecting a lever; require a football mechanism or label the output a screening candidate. Do not equate a non-triggered cutoff with confirmation or a single game with calibration.
- **Confidence:** verified in generation logic and current prose; its existing caveats and provider distinctions should be retained.

### 16. Market completeness cannot be inferred from overround

- **Severity:** minor
- **Location:** [odds.py][odds] `devig()` (32), `hold()` (49); [KBA 01][kba01] §3; corresponding standalone functions.
- **Problem:** `sum(raw)>1` is treated as proof of a complete valid market, while complete zero-margin quotes are rejected and additive devig can return negative probabilities.
- **Failure scenario:** `[+100,+100]` raises “incomplete market,” despite describing a complete fair two-way market if the outcomes are opposite. Two unrelated or mismatched lines can exceed 100% and be normalized as if complementary. `devig([-200,-200,10000], "additive")` returns a negative third probability (**−0.10451**).
- **Fix:** Validate market identity, exhaustiveness and same-line/opposite-side structure in the evaluator. Treat zero overround as already normalized; explicitly handle underround/promotional or mixed-book quotes without diagnosing incompleteness from the sum alone. Check every devig result for finite [0,1] probabilities. Label `hold()` as overround unless a separately defined expected hold is intended.
- **Confidence:** verified numerically. The power method works for the tested ordinary paired markets and does not need replacing.

### 17. Drawdown and calibration diagnostics can give misleading risk conclusions

- **Severity:** minor
- **Location:** [calibration.py][calibration] `drawdown_sim()` (60), `brier()` (19), `log_loss()` (23); [KBA 05][kba05] §7.2; [KBA 01][kba01] §6.
- **Problem:** Drawdown excludes starting equity, scoring helpers allow accidental shape broadcasting, and the suggested logging/baseline recipe is insufficient for the comparisons it promises.
- **Failure scenario:** Three consecutive one-unit losses report maximum drawdown **2**, not **3**, because the first loss becomes the initial peak. Predictions shaped `(2,1)` and outcomes shaped `(2,)` yield Brier **0.41** instead of **0.01** for the paired examples. A Brier below 0.25 can still be worse than the same games' market forecasts. A log with only the chosen side's opening/closing odds cannot reproduce a devigged comparison without complementary quotes; it also needs the actual line when that changes.
- **Fix:** Include time-zero equity in running peaks. Require aligned one-dimensional finite arrays and declared handling for pushes/voids. Log both sides, line, book, quote times, probability basis and settlement. Compare scores with the contemporaneous market on the same held-out observations, with sample uncertainty; don't call market agreement or beating a coin-flip baseline proof of calibration.
- **Confidence:** verified for the numerical bugs and missing log fields; the true predictive value of this engine remains unmeasured.

### 18. Passing tests currently miss semantic failures and can preserve information loss

- **Severity:** minor, but required to close the major findings
- **Location:** [toolkit tests][mathtests]; [conversion tests][profiletests]; [sim_toolkit.py][standalone] self-test ending; [audit_week5_profiles.py][audit].
- **Problem:** Many tests verify normalization or current output conventions without checking the independent meaning of each outcome/field or the end-to-end decision.
- **Failure scenario:** The tests allow the wrong continuous whole-line split because they check push=0 and total=1, and explicitly assert that every converted weapon route count is absent. New key-number tests validate mass and symmetry but not the changed moments. There is no fixture proving that a stale primary input, failed anchor, assumed price or sensitivity flip prevents an actionable result. The standalone self-test prints failures but does not exit nonzero when `fails` is nonempty.
- **Fix:** Add the demonstrated counterexamples as regression tests, then an offline evaluator fixture for eligible BET, ordinary PASS, critical unknown, stale quote, invalid data and operational error. Test parsing by intended field meaning, source retention and a few realistic format variants; use independent expected settlement values. Keep network calls out of ordinary tests. Have the standalone self-test fail its process status and extend parity checks to the shared functions being fixed.
- **Confidence:** verified — all 162 tests pass despite the recorded counterexamples. Existing source-audit tests remain valuable and should not be discarded.

### Binding-rule coverage

“Enforced in code” below means the named helper or audit implements that narrow operation; it does **not** mean a caller must invoke it. “Delegated to the LLM/operator” means the requirement exists as prose or a human step. “Missing” means an operative contract/gate is absent. Operator placement checks remain operator responsibilities under the revised KBA 09, not a demand to build a brokerage or bankroll service.

| Rule | Status | Coverage / gap |
|---|---|---|
| KBA 11 Track A 1: code for probability, devigging, simulation and Kelly | enforced in code | Functions exist and were executed; final user output is not bound to a saved evaluation. |
| Track A 2: model beside devigged market probability | delegated to the LLM/operator | Dated scripts do it; no common report schema. |
| Track A 3: anchor ±2 points; shrink with w=0.15–0.35 | enforced in code, invocation/policy optional | Anchor and blend helpers exist; no mandatory call order, finite gate or policy-range constraint. |
| Track A 4: post-shrink edge below 2pp → PASS | missing | No common verdict gate; also require positive offered-price EV (finding 2). |
| Track A 5: Inputs → Method → Anchor → Numbers → Verdict | delegated to the LLM/operator | No shared brief renderer. |
| Universal 1 / KBA 07 A1/A2: source current facts, never memory | delegated to the LLM/operator | Captures/audit preserve source evidence; converted pricing fields lose it (finding 3). |
| A2: live timestamped injuries/lineups/rotations | missing at pricing boundary | Profiles correctly label historical reports and unknown starters; no machine-enforced current-status gate. |
| A2: actual sourced/supplied odds, never estimated | missing at pricing boundary | Historical prop script demonstrates an assumed-odds path. |
| A2: structural knowledge allowed | delegated to the LLM/operator | Use KB priors as assumptions, not current observations. |
| A2 / Universal 3: mark secondary unknowns, substitute labeled baselines, continue | delegated to the LLM/operator | Profile prose does this; converter and evaluator need provenance/assumption distinctions. |
| A2/A5: condition on critical uncertainty; no actionable BET while unconfirmed | missing | No scenario/result contract or gate, despite availability prose. |
| A3: sources, uncertainty, dynamic, thesis, falsifier, target quote | delegated to the LLM/operator | Profile format captures much of the narrative; scripts do not enforce a final sourced brief. Track A numerical format also applies. |
| A4 / D: no certainty, revenge, due/motivation-only language; never lock | delegated to the LLM/operator | No output language/semantic review layer. |
| A5: plausible endpoints, preserve uncertainty, PASS on thesis flip | missing | Some September 20 sensitivity examples exist; not enforced for new evaluations. |
| A6 / Universal 2: no manufactured pick; clear analytical BET/PASS | delegated to the LLM/operator | September 20 artifacts correctly say PASS/diagnostic; no general decision object. |
| KBA 07 B1: do not judge reasoning from short-run results | delegated to the LLM/operator | Weekly EPA component audits are not outcome calibration; finding 15. |
| B2: schematic evidence rather than emotional narrative | delegated to the LLM/operator | Guides require it; not enforced by calculations. |
| B3: falsifier/confirmation-bias challenge | delegated to the LLM/operator | Profiles have falsifiers; no independent adversarial matchup review. |
| B4: over/star bias and role redistribution | delegated to the LLM/operator | No requirement to evaluate the opposing side and replacement roles consistently. |
| B5 / D: SGP needs direct causal links | delegated to the LLM/operator | Copula accepts numbers without a mechanism; causal support and quantitative joint-model validity are both required. |
| C1: name specific schematic/situational advantage | delegated to the LLM/operator | Generated pass/rush screening sums do not establish a causal advantage. |
| C2: name what market misses | missing at decision boundary | No required gap/explanation or investigated-disagreement record. |
| C3 / D: concrete falsifier | delegated to the LLM/operator | Profile templates require it; audit semantics need finding 15. |
| C4: critical facts verified, secondary uncertainty bounded | missing at decision boundary | Findings 1/3/12. |
| D: sourced current schematic statistics | delegated to the LLM/operator | Audited Markdown has sources; JSON verification semantics are inadequate. |
| D: swapped-teams test | delegated to the LLM/operator | KB rule exists; no workflow check or record. |

| KBA 09 / supporting Track A requirement | Status | Coverage / gap |
|---|---|---|
| Correct source, effective date/window, identity and units | missing at pricing boundary | Captures include useful metadata; values entering helpers carry none. |
| NFL practice participation, critical QB and lineup confirmation | delegated to the LLM/operator | Existing stale/unknown labels are honest; actionable exclusion not enforced. |
| Outdoor weather and relevant situational inputs | delegated to the LLM/operator | Profiles flag pending weather; no game-aware requirement. Other sports' goalie/umpire checks are not NFL requirements. |
| Actual selection, line, price, book, quote time | missing | Primitive odds parameters are not a market contract. |
| Distribution family appropriate to statistic | delegated to the LLM/operator | Caller chooses arbitrary family; KBA 05/06 conflict in finding 11. |
| Simulated variance checked against empirical reference | missing as a gate | Constants/rescaling exist, but no sample provenance or automatic residual/moment comparison. |
| Projected margin ±2, total ±3 | enforced in code, optional | Anchor helper; NaN failure and re-anchoring interpretation need fixes. |
| Whole-number push handling | partially enforced in code | New NFL/Poisson paths handle pushes; general props and downstream EV composition need findings 6/8. |
| Devig complete corresponding market; power when appropriate | partially enforced in code | Power default is sound; market identity/completeness validation missing. |
| Show model vs market probability on same event/basis | delegated to the LLM/operator | Critical for pushed wagers; no typed enforcement. |
| Shrink before evaluating edge | enforced in code, optional | Function exists; sequencing and admissible weight policy are not enforced. |
| Post-shrink ≥2pp and investigate >5pp; PASS/re-anchor >8pp | missing as a decision policy | Probability divergence thresholds are not point-margin tolerances; tests overriding `margin_tol=8` do not implement this rule. |
| Small sample: shrink to sourced priors rather than refuse analysis | delegated to the LLM/operator | Fixed illustrative EPA weights do not automatically reflect sample or role change. |
| SGP: validated joint model; no unsupported +EV | missing as a gate | Copula plumbing is not validation; finding 13. |
| Concrete gap/falsifier; no broadcast/emotion-only reason | delegated to the LLM/operator | No final eligibility review layer. |
| Unknown critical input / sensitivity flip → PASS while continuing useful analysis | missing | Findings 1/12. |
| Final quote/status recheck, shopping/timing | operator responsibility | Reasonable manual step; engine must not claim completion. |
| Stake by precommitted rule, limits, no loss chasing | operator responsibility | Kelly cap alone does not enforce budget/session limits or establish permission to use Kelly; KBA 08 favors flat sizing without validated estimates. |
| Log before settlement; retain probability, line, quote, stake | operator responsibility | Existing suggested log should be expanded for complementary prices, pushes and reproducible CLV (finding 17). |
| Operational failure separate from analytic PASS | missing | Helpers throw/return floats; no run-state/result contract. |

### Football-specific priorities

The current evidence base already contains useful EPA, PROE, player usage, charting and source snapshots. The next inputs should resolve uncertainty in the actual pricing path rather than add more undirected metrics:

1. **Current personnel scenarios:** starter/replacement QB, line combinations, skill-player availability, and role-dependent volume. Historical leading-passer order is not confirmation of the next starter.
2. **Compatible long-term and opponent-adjusted baselines:** preserve provider/sign/play-definition consistency, passing versus designed rushing, and special-teams/defensive-scoring treatment when relating EPA to points. The illustrative 60-play baseline and coefficients need evidence before claiming calibrated scoring.
3. **Residual distributions and usage logs:** evaluate conditional forecast errors and key-number frequencies on a held-out time window; for props estimate zero outcomes, role changes and dispersion from game logs. A published league SD without its conditioning/window is not automatically the right forecast-error SD.
4. **Weather/rest/venue and market snapshots:** use free official/weather/web sources or attributable pastes, record as-of times, and keep unknown critical inputs visible. No paid subscription is needed to make the architecture coherent.

For free historical data, the [nflfastR guide](https://nflfastr.com/articles/beginners_guide.html) documents play-by-play access and analysis. This review relied on the repository's saved 2026 evidence, not a fresh re-verification of the season's personnel or results.

## 3. Architecture decisions to settle before extending the engine

There is no NFL equivalent of the NBA document's six open decisions. These are the six decisions exposed by the implemented NFL architecture:

1. **One evaluator over existing math helpers — agree.** Preserve reusable pure functions; centralize eligibility, quote identity, uncertainty, settlement and report generation in a small adapter used by manual and scripted analysis.
2. **Structured source records as the pricing input — agree.** Prefer the already captured machine-readable evidence, with Markdown as a readable view; keep the converter as a validated importer rather than treating bold prose as authoritative typed data.
3. **One settlement distribution per priced event — agree.** Separate win/push/loss and their probability basis through devig comparison, EV and staking; retire ad hoc PUSH7 arithmetic and ambiguous whole-line helpers from actionable callers.
4. **Key-number heuristic as diagnostic until evaluated — agree.** Keep its coherent cross-line construction, expose actual moments, and test against free historical held-out data before staking from it.
5. **Optional SGP research, singles first for actionable v1 — agree.** Valid marginal prices, source checks and settlement already need work; assumed latent correlation should not become a shortcut to an SGP BET.
6. **Free sources/manual chat plus reproducible local runs — agree.** Source snapshots, manifests, replayable evaluation records and a small log are sufficient; no paid API, always-on service or database is necessary.

## 4. Things that are fine as they are

- Preserve the modular toolkit and standalone convenience file. Current NFL parity tests are useful; fix shared functions consistently rather than undertaking an unrelated packaging rewrite.
- Defensive EPA is correctly treated as offense-signed allowed EPA in `nfl_projection()`; worse opponent defense raises the score. HFA changes margin without changing total, and neutral HFA can be supplied explicitly.
- The new key-number distribution normalizes, respects team reversal, allows non-key integer pushes, and moves exactly the key-bin mass when crossing that line. The pooled absolute-margin lookup is correctly documented as different from a matchup push probability.
- Ordinary Poisson `1-exp(-lambda)` for at-least-one touchdown is correct; the zero-truncated alternative would be wrong for that event. The new strict Poisson over/push/under path handles fractional lines coherently.
- Negative-binomial mean/variance conversion and the tested power-devig direction are correct. Do not replace them to address unrelated gate or settlement errors.
- The Week 5 source audit, source hashes, archive preservation, displayed-value competition ranks, defensive rank direction and provider-definition caveats are substantial useful safeguards.
- Current Markdown explicitly distinguishes old injury reports from upcoming-game status, flags unresolved receiving inputs, separates Sumer from nflverse series and handles byes/neutral sites. Preserve those disclosures when making JSON more complete.
- The September 20 artifacts correctly separate diagnostic market inversion from an independent forecast, record sensitivity assumptions and return PASS. They are better starting patterns for the common evaluator than the September 24 ad hoc script.
- Network-free normal tests and free-source capture are appropriate. Additional counterexamples and an enforced evaluation contract will add more value than simply increasing simulation counts or buying more data.

[probes]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/review_artifacts/review_probes.py
[probe-results]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/review_artifacts/review_probe_results.json
[exports]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sports_sim/__init__.py
[sanity]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sports_sim/sanity.py
[staking]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sports_sim/staking.py
[odds]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sports_sim/odds.py
[props]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sports_sim/props.py
[games]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sports_sim/game_models.py
[calibration]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sports_sim/calibration.py
[parlays]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sports_sim/parlays.py
[models]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/NFL-MODELS.md
[foundations]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/nfl_statistical_foundations.md
[standalone]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/sim_toolkit.py
[converter]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/convert_profile.py
[schema]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/schema_validator.py
[mathtests]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/tests/test_sim_toolkit.py
[profiletests]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/tests/test_convert_profile.py
[colts]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/team_profiles/2026/indianapolis-colts.md
[guide]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/team_profiles/INSTRUCTIONAL-GUIDE.md
[fetch]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/team_profiles/2026/sources/fetch_week5_sources.py
[build]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/team_profiles/2026/sources/build_week5_refresh.py
[apply]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/team_profiles/2026/sources/apply_week5_refresh.py
[audit]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/team_profiles/2026/sources/audit_week5_profiles.py
[legacygame]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/matchup_2026_09_24_atl_gb_game.py
[legacyprops]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/matchup_2026_09_24_atl_gb_props.py
[marketaudit]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/matchup_2026_09_20_market_audit.py
[kba01]: C:/Users/camer/Documents/betting-kb/_core_kb/01-edge-and-market-framework.md
[kba05]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/05-simulation-and-calibration-toolkit.md
[kba06]: C:/Users/camer/Documents/betting-kb/nfl_prediction_engine/06-per-sport-per-prop-evaluation.md
[kba09]: C:/Users/camer/Documents/betting-kb/_core_kb/09-pre-bet-checklist.md
[kba11]: C:/Users/camer/Documents/betting-kb/_core_kb/11-llm-operating-guide.md
