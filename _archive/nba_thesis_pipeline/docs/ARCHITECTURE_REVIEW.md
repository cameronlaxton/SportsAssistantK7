# NBA architecture review — 2026-10-06

## 1. Verdict

Keep the staged pipeline, but resolve findings 1–3 before building verdict generation. Its central promise is currently too strong: checking that a fact ID exists cannot establish that the cited fact supports a claim, and a plausible matchup story plus medium confidence does not establish an attractive quoted bet. The generator is a useful historical baseline, but its selection and sample handling are insufficient for a current rotation or specific defensive coverage. During this review, the operator requested policy changes: KBA 07/09/11 now distinguish qualitative analysis from quantitative checks and operator execution, and KBA 10 and the architecture admit checked free web evidence with no paid API requirement. Those resolved policy conflicts are excluded from the findings below. The remaining changes are targeted contracts, gates, and data additions; they do not require replacing the architecture.

Verification: all **9 existing generator tests passed**, using the bundled Python runtime with the project's installed test packages and a workspace-local temporary directory. Rebuilding the saved BOS raw data reproduced its packet exactly. Additional offline probes confirmed the fallback and KB-loader cases below. No live NBA endpoint or paid API was called. Endpoint documentation confirms available interfaces, not their present uptime or every response semantic. The scaffold's normal config import currently fails because `nba_thesis.schemas.common` is absent, as the design already acknowledges; standalone KB-function checks were isolated from that missing module. No roster, trade, or coach was challenged from memory.

## 2. Findings, most severe first

### 1. Citation existence does not establish support

- **Severity:** blocker
- **Location:** [ARCHITECTURE.md][architecture], §§2, 4–5, especially “That's how ‘never from memory’ ... becomes something the code can check.”
- **Problem:** A real fact ID can accompany an unrelated assertion, and removing an invalid claim does not invalidate downstream reasoning that already used it.
- **Failure scenario:** “BOS switches every screen [F12]” cites a real pace statistic; stage 2 builds a mismatch from that coverage and stage 3 recommends a prop. Alternatively, the coverage claim is removed after stage 4, but a dependent player plot survives with another valid citation.
- **Fix:** Give individual factual claims IDs and explicit support edges, distinguish sourced observation from assumption/inference, validate entity/window/value correspondence where mechanical, and require a support review for semantic claims. Unsupported premises must invalidate their descendants and trigger reassessment, not text deletion. Describe the guarantee as traceability plus checks, not proof against memory. A separate reviewer can still be wrong.
- **Confidence:** verified — the listed check tests unknown/missing IDs, not entailment or dependency invalidation.

### 2. The BET threshold can certify a story without establishing the market gap

- **Severity:** blocker
- **Location:** [ARCHITECTURE.md][architecture], §1 market reveal, §4 `Angle.market_gap`, §5 final verdict; [KBA 07][kba07], C1–C3; [KBA 09][kba09], Track B checklist.
- **Problem:** A free-text market-gap field and medium confidence can pass without evidence that this specific line and price fail to reflect the matchup.
- **Failure scenario:** A defense concedes many threes, the model likes an over, and “the book underrates the matchup” fills `market_gap`; nothing establishes why the offered threshold/price is favorable. An SGP can similarly have causally related legs at an unattractive combined price.
- **Fix:** Require the gap to identify the relevant quote, the evidence for a specific omission, contrary evidence or alternative explanation, and a supported/unsupported disposition. Unsupported or unknown gap means PASS regardless of confidence. The revised §9.5 correctly rejects invented hold/EV; make that requirement operative in the angle/reviewer contract. Do not replace it with probability arithmetic.
- **Confidence:** verified — the verdict gates lack an explicit supported-market-gap test.

### 3. Critical dependencies, uncertainty branches, and market identity are underspecified

- **Severity:** major
- **Location:** [ARCHITECTURE.md][architecture], §§2–5 `Fact`, `CoreDynamic`, `Angle` and guardrails.
- **Problem:** The newly explicit uncertainty policy has no defined structured representation for critical dependencies, branch outcomes, or exact market matching.
- **Failure scenario:** A scorer's over cites a center's “out” fact while that fact is actually questionable; the injury block itself is fresh, so the blanket freshness check passes. Another angle cites a valid 2.5-threes quote but outputs 3.5 or combines prices from different books. A string-valued `dynamic_ref` can be correct while its thesis contradicts the referenced dynamic.
- **Fix:** Define per-angle dependency IDs and criticality, exhaustive applicable branches with verdict/thesis outcomes, resolved status/minutes-restriction fields, and a canonical market key: game, player/team, statistic, side, line, price, book, quote time, and settlement context. Require exact quote equality and use the dependency graph for freshness/uncertainty gates. Semantic consistency still needs review.
- **Confidence:** verified — these relationships and cross-field validations are not specified; this is a contract gap, not a claim that unbuilt validators have malfunctioned.

### 4. Historical total minutes omit important current-player evidence

- **Severity:** major
- **Location:** [Generator][generator], `build_packet()` lines 287–321 and `build_prompt()` lines 407–418; [saved prompt][prompt], Rotation/Roster.
- **Problem:** Taking the first ten players by historical `MPG × GP` discards detailed stats for current high-minute players with fewer games, while departed players occupy slots.
- **Failure scenario:** The supplied run includes Jayson Tatum on the roster with **16 GP, 32.6 MPG**, but omits him from the detailed rotation table. His raw row contains **21.8 PPG and 8.9 3PA**. Two rows explicitly marked off the current roster still consume top-ten slots. New arrivals have only roster metadata because player-stat retrieval is restricted to the target team.
- **Fix:** Keep the historical top-ten table, but add detailed rows for all current-roster players with available stats, or union it with a recent/current-role selection. Fetch historical stats for new arrivals from their prior teams with team/window labels. Keep “no NBA sample,” “no sample with this team,” and “availability unknown” distinct; a roster listing, including a two-way player, is not a confirmed game rotation.
- **Confidence:** verified — demonstrated by the saved files. `MPG × GP` itself is a reasonable approximate historical minutes ordering; the selection boundary is the problem.

### 5. Fallback confuses missing data with a season that has not started

- **Severity:** major
- **Location:** [Generator][generator], `fetch_raw()` lines 158–182, `build_prompt()` lines 372–380, `main()` prior-season message.
- **Problem:** Any missing/zero-GP target-team Base row triggers prior-season substitution and a “season has no games yet” assertion, while an empty current roster can quietly become last season's roster.
- **Failure scenario:** A mid-season empty target-team response leads to last year's stats and possibly roster, with `errors=[]`; the prompt asserts a preseason explanation without checking the schedule. Conversely, an exception in any of the four requested current tables aborts before fallback can occur, even if Base alone could establish preseason emptiness.
- **Fix:** Separate confirmed no-games, empty/malformed response, and request failure. Consult a known season/game state before making the preseason assertion. Fetch/validate Base before secondary tables; preserve fallback reasons and do not substitute an old roster as current. If current roster evidence is unavailable, mark it unavailable and continue historical-only analysis.
- **Confidence:** verified — reproduced offline with substituted endpoint responses. The actual October 6 prior-season stats choice is appropriate and is not a finding.

### 6. First-game data replaces the long-term baseline completely

- **Severity:** major
- **Location:** [Generator][generator], `fetch_raw()` lines 164–182, `build_prompt()` lines 378–380; [metrics guide][metrics], §0.3; [KBA 09][kba09], Track B sample check.
- **Problem:** Once `GP > 0`, the packet retains only current-season stats and a generic team-games warning, without the baseline needed to obey that warning.
- **Failure scenario:** After one game, a team is ranked first defensively and a new bench player has extreme shooting/usage rates; the LLM is told to use baselines but has none. Later, a team has 30 games while an individual player or play type still has a tiny sample, and no warning appears.
- **Fix:** Retain separately labeled prior-season and recent/current windows during low-sample periods, with player/play-type sample counts and explicit role-change caveats. Supply league baselines where historical personnel no longer apply. Keep weighting qualitative for Track B; do not invent priors or treat the 20-game switch as universal stabilization.
- **Confidence:** verified.

### 7. Synergy coverage is lost and its categories invite the wrong inference

- **Severity:** major
- **Location:** [Generator][generator], `_playtype_entries()` lines 265–269, `build_prompt()` lines 401–406; [saved raw offensive Synergy][synergyraw]; [saved prompt][prompt], data window/play types.
- **Problem:** Distillation drops `GP`, `POSS`, and grouping/window metadata and gives no explanation of what play-type efficiency/frequency can establish.
- **Failure scenario:** The saved BOS Transition row has **GP=80**, while the prompt's general window says **82 games**; both offensive and defensive play-type tables lose their coverage counts. A high pick-and-roll-ball-handler percentile is read as proof of successful drop coverage or total pick-and-roll defense, neither of which the table itself identifies.
- **Fix:** Preserve per-row coverage and possessions with units, explain percentile direction, and state that recorded play-type outcomes do not identify coverage or every downstream outcome of an initiating action. Validate expected team/type/grouping and classify empty results explicitly. The [Synergy endpoint documentation](https://github.com/swar/nba_api/blob/master/docs/nba_api/stats/endpoints/synergyplaytypes.md) exposes `GP` and `POSS`; there is no need to discard them.
- **Confidence:** verified for omitted coverage; exact endpoint attribution conventions beyond returned fields need checking before stronger interpretation. I am not asserting the endpoint is broken.

### 8. Key basketball questions cannot be answered from the present packet

- **Severity:** major
- **Location:** [metrics guide][metrics], §2 Key Rotation/Defensive Scheme; [Generator][generator], `TEAM_METRICS`, `fetch_raw()` and `build_packet()`.
- **Problem:** The requested output includes closing roles, coverage-related weaknesses, and injury redistribution without direct lineup, location, or conditional-role evidence.
- **Failure scenario:** Full-season team averages and player MPG are used to identify the closing five or the beneficiary of a missing center; a high opponent 3PA rate is treated as a corner-three vulnerability despite no location split.
- **Fix:** Add the following limited evidence in priority order; mark unanswered questions unknown until it exists. These interfaces are documented, but query semantics and live completeness should be validated on saved fixtures before reliance.
- **Confidence:** verified for missing inputs; any particular resulting mistaken LLM inference is a risk rather than an observed profile error.

| Priority | Input | Why it matters / available route |
|---|---|---|
| 1 | Recent player minutes/usage plus full-season anchor; schedule, rest and venue | Establish current roles and back-to-backs before interpreting performance. Existing [LeagueDashPlayerStats](https://raw.githubusercontent.com/swar/nba_api/master/docs/nba_api/stats/endpoints/leaguedashplayerstats.md) supports date/recent-window filters; [ScheduleLeagueV2](https://raw.githubusercontent.com/swar/nba_api/master/docs/nba_api/stats/endpoints/scheduleleaguev2.md) provides game/venue/time fields. Compute rest from actual dates/status; arena sequence only approximates travel. |
| 2 | Offensive and opponent shot location, plus relevant player shot diet | Separate rim, corner-three and above-break exposure; team-wide 3PA rate cannot do that. [LeagueDashTeamShotLocations](https://raw.githubusercontent.com/swar/nba_api/master/docs/nba_api/stats/endpoints/leaguedashteamshotlocations.md) is a starting point; validate opponent and player variants before assuming identical shapes. |
| 3 | Common five-man groups and player on/off, with minutes/possessions | Test which units actually play and whether the mechanism depends on personnel. Use [LeagueDashLineups](https://raw.githubusercontent.com/swar/nba_api/master/docs/nba_api/stats/endpoints/leaguedashlineups.md) and [TeamPlayerOnOffDetails](https://raw.githubusercontent.com/swar/nba_api/master/docs/nba_api/stats/endpoints/teamplayeronoffdetails.md). Raw on/off is confounded by teammates/opponents; it is not a causal injury adjustment. |
| 4 | Home/road and closing/clutch context only when relevant | Location filters can test venue-sensitive claims; clutch/period data helps identify usage in selected late-game situations, not a stable universal closing lineup. Clutch efficiency is lower priority because samples are narrow. The [clutch endpoint](https://raw.githubusercontent.com/swar/nba_api/master/docs/nba_api/stats/endpoints/leaguedashteamclutch.md) exists; do not substitute clutch ratings for a season baseline. |

### 9. Semantic guardrails are presented as if string checks could enforce them

- **Severity:** major
- **Location:** [ARCHITECTURE.md][architecture], §5 falsifier, banned-language, projection, SGP and consistency rows.
- **Problem:** Length, keywords, and nonempty causal-link text admit unsupported reasoning while rejecting valid discussion.
- **Failure scenario:** “If the opponent executes its preferred adjustments effectively” is long but generic; “If they switch” may be short yet specific in context. “Minutes restriction due to injury” contains `due`, while “pound this pick” avoids the ban. “Seven chances in ten” avoids `%`; quoting a sourced forecast could exploit the current “quoting a fact” exception even though the revised Track B rules prohibit forecast output. Two SGP legs can contain prose called a causal link without supporting evidence.
- **Fix:** Use lexical checks as flags, with boundaries and context, not semantic proof. Structure a falsifier as actor/action/observable/mechanism reversal and review its specificity. Distinguish historical-rate evidence, market quotes and prohibited forecasts by type. A prohibited forecast should fail validation or force reassessment, not be stripped while its conclusion survives. Require source-supported causal edges and an explicit reviewer disposition for SGPs and consistency.
- **Confidence:** verified — the proposed heuristics are explicit; exact production false-positive rates remain unmeasured.

### 10. The red team has neither guaranteed coverage nor independent evidence selection

- **Severity:** major
- **Location:** [ARCHITECTURE.md][architecture], §1 red-team rationale, §4 Stage 4, §8 tests.
- **Problem:** A separate prompt can share the author's premises and omissions, while the output contract does not explicitly require one unique decision for every angle.
- **Failure scenario:** Both calls infer drop from the same metrics and the reviewer upholds it; alternatively, stage 4 returns valid JSON for three of four angles and the unreviewed angle survives unless coverage is checked separately.
- **Fix:** Require exact angle-ID coverage, reject missing/duplicate/unknown decisions, and make the reviewer first extract contrary evidence and unsupported premises before seeing the author's confidence. Require the strongest competing explanation and a factual disposition of the falsifier. In the manual workflow, use a fresh context with the reviewed packet; use separately gathered free counterevidence when needed. A different model is optional and no paid access is necessary. Neither a different call nor model proves independence.
- **Confidence:** verified for the missing contract; correlated reviewer failures are suspected until evaluated.

### 11. Market blinding is acknowledged but not tested across every input channel

- **Severity:** major
- **Location:** [ARCHITECTURE.md][architecture], §§1–2 and §8; [Generator][generator], `build_prompt()` rule 1; [KB loader][kb], `SharedKB.render()`.
- **Problem:** The revised design recognizes market-bearing prose, but its testing plan still checks only whether market facts appear in early prompts.
- **Failure scenario:** A profile says “the total has fallen sharply,” an injury note mentions a spread move, or a manual chat retains the original sportsbook paste. Stage 1 is labeled blind despite having market information. General KB examples are not necessarily game-specific leakage, but numeric injury/home/rest priors in KBA 03 can still anchor a prohibited pseudo-projection.
- **Fix:** Build early prompts from an explicit allowlist of sanitized evidence and clean context; test news/profile/note/history contamination, not just `kind=market`. Record exposure and freeze the initial dynamics before reveal. In stage 3, require a change log for revisions rather than allowing the original blind thesis to be silently rewritten. Review KB numerical priors as structural assumptions, never game-specific verified facts.
- **Confidence:** verified for the test/input-contract gap; the policy prohibition itself was fixed during this review.

### 12. A seven-day profile cache can outlive the facts it summarizes

- **Severity:** major
- **Location:** [ARCHITECTURE.md][architecture], §§1–3 profile cache and §9.3; [Generator][generator], `build_prompt()` output header, lines 389–393.
- **Problem:** Cache age alone does not bind a profile to the roster, coaching evidence, source windows or assumptions on which it was generated.
- **Failure scenario:** A profile created yesterday from last season's raw files passes the seven-day check after a material rotation change; its Markdown header retains only a fetch date, and the profile fact hides the dependent sources.
- **Fix:** Persist a profile manifest with source-packet/roster/coach/guide hashes, generation time, evidence times, and claim-level source/assumption references. Invalidate on relevant evidence changes, not just age. The revised KB now requires this provenance; specify its cache behavior before implementation.
- **Confidence:** verified — the manifest and dependency-based invalidation are absent from the design.

### 13. The KB boundary can be bypassed or silently weakened by configuration

- **Severity:** major
- **Location:** [KB loader][kb], `extract_track_b_rules()` lines 67–80 and `load_shared_kb()` lines 83–106; [settings][settings], `[kb]`.
- **Problem:** Exact filename matching and loose heading extraction neither enforce canonical track isolation nor require all mandatory rule blocks.
- **Failure scenario:** `kb_files=("./08-staking-and-bankroll.md",)` loads the blocked Kelly file; an empty file list loads no KBA 07; and a Track B heading without a Universal block is accepted. All three were reproduced with the loader functions offline.
- **Fix:** Resolve and validate canonical paths within the KB root, allow only approved files/sections, require KBA 07 and the sourcing policy, and parse/validate both Track B and Universal blocks inside the intended instruction fence. If KBA 09 text is added later, load only its shared and Track B sections. Add malformed/missing-section and alias-path fixtures.
- **Confidence:** verified. The default settings do not currently load KBA 08; this is a boundary/configuration failure, not a claim that default prompts contain it.

### 14. Failure/replay artifacts cannot reliably distinguish runs or reproduce policy

- **Severity:** major
- **Location:** [ARCHITECTURE.md][architecture], §§4, 6–8; [Generator][generator], `main()` lines 449–463.
- **Problem:** A date/matchup directory and packet/KB hashes alone do not preserve immutable run identity, the exact evaluation policy, or failed-stage state.
- **Failure scenario:** A second run overwrites the first; replay a week later uses today's clock or modified settings and changes freshness verdicts without indicating why. A failed stage leaves an old successful brief in the same directory. Re-running generator `--from-raw` also overwrites its packet/prompt under the current guide/code.
- **Fix:** Use unique immutable run IDs and a manifest containing packet/source snapshots, original evaluation time, settings, KB text, prompts/responses, schema/code versions, and stage status/errors. Save completion atomically. Distinguish exact replay under original inputs/time/policy from re-evaluation under new guardrails, writing the latter to a new output. Persist failure metadata without issuing a market verdict; keep valid partial/conditional analysis when available.
- **Confidence:** verified — these distinctions are not specified.

### 15. The test plan mostly confirms that checks can fire, not that the promised guarantees hold

- **Severity:** major
- **Location:** [Tests][tests], existing nine tests; [ARCHITECTURE.md][architecture], §8.
- **Problem:** Synthetic nonoverlapping tables and one positive example per guardrail miss realistic cross-stage, boundary, and false-rejection cases.
- **Failure scenario:** All current tests pass despite the saved-run rotation omission and differing Synergy sample sizes; an irrelevant real citation, duplicate review ID, omitted minutes restriction, or dependent claim surviving deletion is never exercised.
- **Fix:** Add small offline fixtures for the demonstrated cases, current/prior/failed fetch states, missing datasets, trade/team-split joins, unknown restrictions, stage reference/quote mismatch, leakage, semantic false positives and run/replay identity. Freeze the supplied real raw shapes as a regression fixture. Add a modest human-scored adversarial review set using the existing manual chat workflow; canned JSON alone cannot validate reasoning. Keep routine tests network-free.
- **Confidence:** verified — all nine current tests pass, and none calls `fetch_raw()`.

### 16. Fetching discards useful partial results and lacks response-level availability checks

- **Severity:** minor
- **Location:** [Generator][generator], `_call()` lines 118–127, `_first()` lines 130–131, `fetch_raw()` lines 184–214 and `main()`.
- **Problem:** Data are saved only after the full fetch returns; any one Synergy failure discards all successful play-type rows, while an empty successful response can go unreported.
- **Failure scenario:** The twentieth Synergy request fails after nineteen succeed, and both play-type groups become empty. A mandatory player request failure loses already downloaded team/roster data; a response with an unexpected first dataset may be treated as the intended table.
- **Fix:** Persist each endpoint result with parameters, dataset name, timestamp, and success/empty/error status. Keep optional successes with an explicit incomplete-coverage warning; do not treat partial frequencies as a complete mix. Select named datasets and validate required fields. Retain bounded retries, but retry transient errors separately from schema/programming errors, honor any exposed retry delay, and add jitter/shared throttling if concurrency is introduced.
- **Confidence:** verified for control flow; whether 0.6 seconds is a sufficient service rate is **suspected/unknown**. There is no demonstrated universal safe request interval, and no need to purchase another API.

### 17. Shared columns overwrite distinct statistics

- **Severity:** minor
- **Location:** [Generator][generator], `_merge_team_tables()` lines 240–247; [saved Base][baseraw] and [saved Opponent][oppraw].
- **Problem:** Unqualified `dict.update()` makes the last table win even when matching column names have different semantics.
- **Failure scenario:** The saved BOS Base `PLUS_MINUS=7.7` becomes Opponent `PLUS_MINUS=-7.7`; `MIN` changes from 48.1 to 3946.0 and back through the merge. A later added metric could silently consume the wrong value.
- **Fix:** Use explicit per-metric table ownership or namespaces and validate genuinely shared identity/record fields. Add a realistic collision fixture.
- **Confidence:** verified. None of the current displayed `TEAM_METRICS` was shown corrupted by these collisions; this is a latent bug, not an incorrect current net rating.

### 18. Interpretation guidance overstates what aggregate rates identify

- **Severity:** minor
- **Location:** [metrics guide][metrics], §§1–3; [Generator][generator], `TEAM_METRICS` and `_fmt()`/table headers.
- **Problem:** Several descriptions invite an LLM to turn a descriptive rate or rank into a tactical diagnosis without the separating evidence.
- **Failure scenario:** High pace/3PA/AST becomes “read-and-react,” high ORB% establishes a deliberate crash-versus-retreat tradeoff, or a team's worst-ranked style metric is called a weakness even when low pace is intentional. `USG%=0.216` is read as 0.216 percent because fraction units are unstated; `3PA` is per game but lacks `/game`.
- **Fix:** Call those patterns hypotheses with named alternative explanations: AST% is assisted makes, not pass volume; FT rate does not locate drives; opponent 3PA rate does not locate shots or identify coverage. Restrict “worst rank” weakness selection to relevant quality metrics and magnitude/context, not style ranks. Qualify the 40/25/20/15 Four Factors weights as historical heuristics, not fixed present-day explanatory shares; research explicitly revisits these sensitivities ([Four Factors Revisited](https://arxiv.org/abs/2305.13032)). Label fraction columns or render them as percentages, and label counting stats per game. Do not multiply PPP or per-game values by 100.
- **Confidence:** verified for ambiguous guidance/units; no incorrect percentage conversion was observed in the generator itself.

### KB rule coverage after the requested corrections

The following labels describe responsibility in the **proposed design**: **enforced in code (planned)** means an explicit mechanical gate is specified but not built; **delegated to the LLM** means a prompt/reviewer bears the semantic judgment; **missing** means an operative requirement is not adequately specified. No proposed runtime guardrail is certified implemented. Existing generator transformations and KB loading do not enforce a betting verdict.

| Binding rule | Status | Coverage or remaining gap |
|---|---|---|
| KBA 07 A1: sourced context over eloquence | delegated to the LLM | Citation syntax planned in code; actual support remains findings 1/12. |
| A2: current scheme source/profile, never memory | delegated to the LLM | Current-profile provenance and support need findings 1/12. |
| A2: live timestamped injuries, lineups, rotations | enforced in code (planned) | Age/presence gates; per-player role/restriction dependencies need finding 3. |
| A2: supplied/live odds, never estimates | enforced in code (planned) | Market fact required; exact identity/value equality still finding 3. |
| A2: structural KB knowledge allowed | delegated to the LLM | Distinguish structural principles from current-team facts; §2 currently says every claim needs a fact ID without defining IDs for KB principles. |
| A2: unavailable secondary metrics labeled, baseline substituted, continue | delegated to the LLM | Labels/output are specified; supplied baselines and sensitivity coverage remain findings 3/6. |
| A2: conditional critical-input analysis; no actionable BET while unconfirmed | enforced in code (planned) | Revised §5 states it; branch/status structure needs finding 3. |
| A3: sources/times → unverified context → dynamic → thesis → falsifier → targeted market | enforced in code (planned) | Renderer order specified. Preserve reasons/context for killed/PASS angles, not only survivors. |
| A4: language discipline, including hammer/due/regression/motivation/certainty | delegated to the LLM | Partial keyword gate; omissions and false positives in finding 9. |
| A5: carry uncertainty, evaluate alternatives, PASS on flip | enforced in code (planned) | Revised §5 states the gate; missing branch contract in finding 3. |
| A6: do not manufacture a pick; PASS/zero angles valid | delegated to the LLM | Zero angles mechanically allowed; supported market-gap threshold is finding 2. |
| B1: short-run wins/losses do not validate reasoning | delegated to the LLM | KBA 07 supplies it. Excluding automated result tracking from v1 is acceptable. |
| B2: reject emotion-only narratives | delegated to the LLM | Red team and partial language gate; finding 9. |
| B3: explicit falsifier before locking verdict | delegated to the LLM | Stage order exists; independence/coverage remain finding 10. |
| B4: challenge over/star bias; examine role-player usage pivots | delegated to the LLM | Stage 2 addresses role players; no requirement to test a plausible under/alternative angle when over bias is material. |
| B5: supported direct SGP causal links | delegated to the LLM | Link-presence gate planned; proof/support remains findings 1/9. |
| C1: specific schematic/situational edge, not fame | delegated to the LLM | Stage dynamics/thesis and red team. |
| C2: supported answer to what this market misses | missing | Free-text field without an explicit supported/unsupported gate; finding 2. |
| C3: exact breaking adjustment/script | delegated to the LLM | Falsifier quality cannot be established by length; finding 9. |
| C4: critical inputs confirmed; secondary uncertainty bounded | enforced in code (planned) | Policy now consistent; dependency completeness needs finding 3. |
| D: reject motivation-only reasoning | delegated to the LLM | Red team; lexical limitations in finding 9. |
| D: no recommendation without specific falsifier | delegated to the LLM | Presence planned in code, specificity semantic. |
| D: no SGP without supported causal links | delegated to the LLM | As B5. |
| D: current schematic/lineup statistics sourced | enforced in code (planned) | ID presence only; semantic gap finding 1. |
| D: swapped-teams test | delegated to the LLM | Explicit stage-4 task. |
| D: never say lock | enforced in code (planned) | Keyword gate listed, but “incidental” flag-only exception conflicts with the absolute output prohibition; ensure renderer omits the prohibited phrasing even when reporting a rejection. |

All [KBA 09][kba09] quantitative model checks (distribution, variance, margin/total anchors, soccer draw range, push probability), quantitative edge checks (devig, model/market probabilities, shrinkage, 2/5/8-point thresholds), and quantitative SGP pricing apply to **Track A only**. Their absence from NBA Track B is now explicitly **not a missing requirement**.

| Applicable KBA 09 requirement | Status | Coverage or remaining gap |
|---|---|---|
| Sourced current facts; correct entity/window/units; effective and retrieval times | enforced in code (planned) | Revised packet fields/source policy; evidence correspondence and generator metadata still findings 1/5/7/12. |
| Injury confirmation, NBA minutes restrictions and current role | missing | Generic injury-block gate cannot establish explicit per-player restrictions/roles; finding 3. |
| Other sports' goalie/starters/weather/official checks | not applicable | NBA scope; do not manufacture these inputs. |
| Exact market/book/quote identity | missing | Canonical selection/quote equality not specified; finding 3. |
| Disclosed secondary assumptions and conditional uncertainty | delegated to the LLM | Baselines and branch coverage need findings 3/6. |
| Sourced dynamic, price-specific gap and specific falsifier | delegated to the LLM | Gap acceptance gate missing; findings 1/2/9. |
| Small samples use sourced baselines; current-role changes considered | missing | Generator's one-window fetch and warning do not supply baselines; finding 6. |
| Contrary evidence, swapped teams, no emotional/fame-only reasoning | delegated to the LLM | Red team; finding 10. |
| SGP causal support and actual combined quote, no invented +EV | delegated to the LLM | Revised policy fixed; enforce support and exact quote as findings 2/3/9. |
| Low/Medium/High, no confidence-to-probability conversion | enforced in code (planned) | Enum/threshold planned; prose forecast detection still finding 9. |
| Brief order, explicit verdict and remaining uncertainty | enforced in code (planned) | Renderer specified; branch contract and all-killed output need coverage. |
| No probabilities/projections/fair lines/EV/Kelly in Track B | enforced in code (planned) | Current quote exception and string detector require finding 9. |
| Operational error distinguished from analytical PASS | missing | Revised prose requires it; manifest/result-state contract still finding 14. |
| Final recheck, line shopping/timing, flat-unit stake, limits, logging, no loss-chasing | operator responsibility | Explicitly outside analysis engine per revised KBA 09/architecture. Not an engine defect; brief must not falsely mark them complete. If loss-chasing is disclosed, no dedicated input/gate is specified. |

| KBA 11 Track B / Universal rule | Status | Coverage or remaining gap |
|---|---|---|
| Track B 1: coaching/coverage, injury dependencies, rest/travel | delegated to the LLM | Data insufficiencies in finding 8; schedule source now identifiable. |
| Track B 2: qualitative confidence; no probability/projection/stake output | enforced in code (planned) | Finding 9 covers semantic enforcement. |
| Track B 3: causal SGP links do not establish price value | delegated to the LLM | Policy corrected; findings 2/3/9 remain. |
| Track B 4: ordered Matchup Thesis output | enforced in code (planned) | Renderer specification. |
| Track B 5: active-track checklist; operator execution boundary | delegated to the LLM | Extracted rule now states the boundary; KBA 09 full applicable checks are not loaded as a dedicated checklist or fully represented in schemas. |
| Universal 1: source current claims, never memory, free web verification | delegated to the LLM | Source policy corrected and KBA 10 added to settings; support checks/loader guarantees remain findings 1/13. |
| Universal 2: explicit analytical BET/PASS; useful analysis; separate errors | enforced in code (planned) | Verdict rendering specified; error/result states need finding 14. |
| Universal 3: labeled secondary priors, propagate uncertainty, no BET on unknown critical primary, never lock | delegated to the LLM | Planned age/branch/language gates cover parts; findings 3/6/9 remain. |

The remaining explicit contradictions are narrow: §5's “strip and flag” forecast policy can retain a forecast-derived conclusion, its quote exception is broader than the revised permission for historical rates/actual market quotes, and its incidental-language exception does not honor the absolute no-lock output rule. These are finding 9, not the resolved quantitative-versus-qualitative checklist conflict.

## 3. Decisions — architecture §9

1. **Inputs — agree with the revised free-web/paste default; disagree with the original paste-only restriction.** Official reports and accessible bookmaker pages can satisfy the source contract without paid APIs; inaccessible quotes still need a user paste.
2. **Evidence boundary — agree with versioned packets plus web research.** Admit and snapshot checked new evidence before using it, then rerun affected stages; neither unrestricted uncaptured browsing nor a total web ban is necessary.
3. **Profiles — agree with manual prompt export/import as the default under the no-paid-API constraint.** Add a source manifest and verification step so an imported profile is not accepted merely because it has the four headings.
4. **Staking — agree.** Leave flat-unit sizing and limits to the operator; the revised KBA 09 no longer requires Track B probabilities or in-engine Kelly.
5. **Markets — disagree with SGP recommendations in initial v1.** Start with singles, including moneyline when useful; a moneyline and spread represent different events, while SGP causal evidence alone leaves the combined-price burden unresolved. SGPs can remain exploratory/PASS until those contracts are implemented.
6. **Cost — agree with the revised no-paid-API/manual-stage workflow; disagree with the original mandatory four paid Opus calls.** Choose effort only after measuring failures in the existing workflow, and require clean stage contexts so manual reuse does not undo blinding or adversarial review.

## 4. Things that are fine as they are

- The pipeline's separation of fetching, distillation, reasoning, review, and rendering is worth keeping.
- Rank direction is correct for the listed metrics: lower defensive rating/own turnover rate/opponent eFG/ORB/FT rate is better; higher forced opponent turnover rate is better. Pace, 3PA rate, AST%, and opponent 3PA rate are appropriately marked style metrics.
- Competition ranks and exact-value ties are implemented coherently; missing values are excluded and the denominator is displayed. There is no demonstrated tie-ranking bug.
- `FG3A/FGA` and opponent `FG3A/FGA` use the correct columns. Ratios derived from rounded per-game values are approximate, but no material error was demonstrated here.
- PLAYER_ID joins and explicit departed/new-player flags are better than matching names or silently reusing an old roster. Duplicate/team-split and two-way availability semantics still need fixtures; no endpoint behavior is asserted from guesswork.
- Using 2025–26 stats with the live 2026–27 roster on October 6 is reasonable because it is disclosed. The supplied roster/coaches are not disputed.
- Historical rates remain fractional consistently; `_fmt()` does not incorrectly multiply counting statistics. The issue is labeling, not a demonstrated arithmetic bug.
- Raw-data retention, network-free distillation tests, bounded retries, optional Synergy, expected zero-angle outputs, and a reviewer that cannot upgrade a verdict are sound choices.
- Do not add paid sources or outcome-calibration infrastructure merely to address this review. Neither is necessary to resolve the findings.

[architecture]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/docs/ARCHITECTURE.md
[generator]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/nba_team_profile_generator.py
[tests]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/tests/test_profile_generator.py
[metrics]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/nba_qualitative_metrics.md
[kb]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/src/nba_thesis/kb.py
[settings]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/config/settings.toml
[kba07]: C:/Users/camer/Documents/betting-kb/_core_kb/07-reasoning-discipline-and-guardrails.md
[kba09]: C:/Users/camer/Documents/betting-kb/_core_kb/09-pre-bet-checklist.md
[prompt]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/data/tmp/BOS_2026-27_20261006-112927/prompt.md
[synergyraw]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/data/tmp/BOS_2026-27_20261006-112927/raw/playtypes_offensive.json
[baseraw]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/data/tmp/BOS_2026-27_20261006-112927/raw/league_base.json
[oppraw]: C:/Users/camer/Documents/betting-kb/nba_reasoning_engine/data/tmp/BOS_2026-27_20261006-112927/raw/league_opponent.json
