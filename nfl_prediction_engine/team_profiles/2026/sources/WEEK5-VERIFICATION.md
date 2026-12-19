# Week 5 profile refresh — October 6, 2026

Historical scripts are preserved in the [profile scripts archive](../../../../_archive/historical-research-2026/nfl/profile-scripts/); these notes describe the dated release, not an active refresh procedure.

All 32 active profiles now cover completed 2026 regular-season Weeks 1–4, with Week 4 results and Week 5 fixtures. Carolina and Kansas City have Week 5 byes; their profiles explicitly show Week 6 as the next played game. No betting projections were generated.

The previous profiles and index are preserved in [the Week 4 archive](../archive/week-4/). Its hash manifest protects the saved copies. The October 3 enrichment archive and earlier weekly archives are untouched. The canonical active directory remains `team-profiles/2026/`; the old flat `teams/` directory was not changed.

## Coverage and source windows

| Input | Coverage | Source/window |
|---|---|---|
| Results and records | 64 games; 128 team-games | Fresh nflverse PBP, Weeks 1–4; all 16 Week 4 scores agree with NFL summaries |
| EPA/play, pass, rush, success and ranks | 32 teams | Sumer tables published October 6, 03:51 AM EST (provider label) |
| Personnel | 32 teams | Counts and displayed percentages reconcile; missing groups remain UNVERIFIED |
| QB, RB, target share and YPRR | Current provider rows | Sumer player tables published October 6, 04:55 AM ET; player exposure varies |
| Explosive receptions | 118 retained weapon rows | Valid completed nflverse receptions, matched by team and unique player ID |
| PROE, neutral tempo and dropbacks | 32 teams, four games each | Fresh nflverse PBP; exact filters and play IDs saved |
| Four-man rush | 63/64 games charted | FTN; Atlanta–New Orleans Week 4 absent; both teams disclose three-game exposure |
| Staff and depth charts | 32 teams checked | Official pages retrieved October 6; listings are unofficial and do not confirm starters |
| Injury/practice tables | 32 teams checked | NFL and team pages still display Week 4; historical designations explicitly labeled |
| Week 5 Monday practice | Tampa Bay/Dallas; 17 player rows | October 5 official estimated walkthrough report; final designations pending |
| Postgame injury news | NFL injury tray and linked articles checked | Dated injuries/long-term absences added; no pending injury is converted to a Week 5 OUT designation |
| Pressure, stuff, YBC, motion and coverage | Historical context | Sharp tables remain September 29 / Weeks 1–3; four-game values UNVERIFIED |

Raw captures, original URLs, UTC retrieval times, byte counts and SHA-256 hashes are in [week5-source-manifest.json](week5-source-manifest.json). Evidence: [week5-refresh-evidence.json](week5-refresh-evidence.json). Operational audit: [audit_week5_profiles.py](../../../../_archive/historical-research-2026/nfl/profile-scripts/audit_week5_profiles.py), with result saved to [week5-audit-result.json](week5-audit-result.json).

## Definitions and separation of providers

**Cumulative Sumer EPA:** retain offense-signed values. Lower defensive allowed EPA is better. Ranks are computed from the published rounded values; equal displayed values share competition ranks. Total offense EPA divided by personnel-charted plays reconciles to displayed EPA/play within rounding tolerance. Personnel rates reconcile to group counts divided by each team's total charted plays. Sumer's success definition remains distinct from KBA's down/distance measure.

**Week 4 nflverse EPA:** valid live pass/run plays with EPA, excluding deleted plays, two-point attempts, kneels and spikes. Dropbacks use `qb_dropback == 1` or `pass == 1`, including sacks and scrambles. Designed runs are run plays excluding scrambles. Game success is the fraction with EPA greater than zero. Turnover plays count an interception or lost fumble once. These are game-level nflverse values, not increments reconstructed from rounded cumulative Sumer rates.

**Hypothesis audits:** prior hypotheses remain quoted from the archived profile. Each scorecard now reports two separate results. The **directional component** is the sign of the one passing/rushing EPA component selected for that prior, conditional on the saved minimum sample: *supported*, *contradicted*, *insufficient sample* or *not tested* (pressure priors, which sacks and EPA cannot test). The **mechanism** stays *Inconclusive*: without compatible charting, availability and causal attribution, one game's sign neither confirms nor falsifies the hypothesis. (The original October 6 render labeled the same results Confirmed/Falsified; see the addendum.) Each previously specified numeric falsifier is evaluated separately as a directional cutoff where compatible inputs exist; a triggered cutoff contradicts only its component, and one that does not trigger does not confirm anything. Tests originally specifying Sumer EPA/pass or EPA/rush are labeled as nflverse proxies; literal provider-specific tests remain UNVERIFIED.

**Upcoming levers (Section 5):** pass and rush opportunities are both scored against compatible baselines before one is selected: offense EPA/play type minus the 32-team mean of displayed Sumer values, plus the opponent's allowed EPA minus its 32-team mean. The selected lever is labeled a *screening candidate* because no football mechanism is established. Its falsifier is pre-registered in [week5-hypotheses.json](week5-hypotheses.json) with the observable, definition, direction, threshold, threshold basis and minimum sample: the next game's nflverse EPA per dropback (≥20) or per designed run (≥15) at or below the play-weighted nflverse Weeks 1–4 league mean (+0.070 per dropback, −0.074 per designed run, Week 4 nflverse filters above). Clearing a threshold is directional support only.

**PROE:** arithmetic mean of nflfastR `pass_oe` on pass/run plays with a model value, excluding kneels, spikes and two-point attempts. Units are percentage points. Every value reconciles to `100 × (pass − xpass)`. This is all-situation PROE, not neutral-situation PROE.

**Neutral tempo:** the same custom game-clock filter used October 3: immediately adjacent live pass/run PBP rows, same offense/drive/quarter, quarters 1–3, score differential within eight points, more than two minutes remaining in the half, neither row a timeout, spike, kneel or two-point play, and a positive clock difference no greater than 60 seconds. Both endpoints satisfy the filter; intervening administrative rows break the interval. This is game-clock snap spacing, not Sharp play-clock time consumed. Individual intervals remain in the evidence file.

**Dropbacks:** valid statistical pass/run/spike plays; attempts excluding sack-coded attempts + sacks + scrambles; exclude deleted and two-point plays. Statistical spikes remain included and separately counted. This denominator is not automatically compatible with a routes provider's eligibility rules.

**FTN four-man rush:** four reported rushers divided by joined defensive statistical dropbacks with a positive reported rusher count; exclude spikes and two-point plays. Uncharted and zero/missing rusher rows are excluded and disclosed. Atlanta/New Orleans have no Week 4 FTN observations; their rates are not represented as four-game coverage. Do not infer four-man usage from one minus blitz rate.

**Receiving explosions:** valid completed receptions with at least 20 receiving yards. Team and unique nflverse player IDs constrain the matching. Sumer receptions/yardage and routes/YPRR arithmetic are checked separately. Explosive counts are sourced to nflverse in this update; no new four-week PFR cross-check is claimed. A verified zero is an observed count, not a replacement for a missing identity.

**Routes:** the current FTN charting file has no all-player routes-run field, and the freshly checked participation release still ends at 2025. Route share stays UNVERIFIED. Offensive participation and target-receiver route observations are not routes run. Provider-reported YPRR may remain usable where its receiving totals and arithmetic reconcile, but does not establish a cross-provider route share.

## Personnel changes and remaining exceptions

- New England's current chart lists **Ben Brown at RG**, resolving the previous blank first slot. All 160 first-listed OL slots are now populated. Listings still require game-day confirmation.
- Tampa Bay and Dallas now include the October 5 Week 5 estimated practice report. This supersedes older practice rows for listed players, without turning FP/LP/DNP into final game status. Tyler Smith's return-to-practice window is open, but activation remains undecided. Dallas confirms Joey Porter Jr. was traded from Pittsburgh before Week 4; both profiles explicitly correct the older Pittsburgh injury-table context.
- Atlanta's Monday pregame report confirms Divine Deablo and Samson Ebukam were available and Saints Travis Etienne/Kaden Elliss unavailable in Week 4. These are historical final availability checks, not Week 5 designations.
- Houston's current official page retains the same depth-chart image, dated September 29. The image was freshly downloaded and visually checked; the old transcription matches its OL and QB listings. It is not described as a newly published October 6 chart.
- Lamar Jackson's ankle injury, Marcus Mariota's knee injury and the Barkley/Bigsby RB changes require Week 5 availability and redistribution checks. Sunday observations do not imply that all affected players are OUT in Week 5.
- Long-term primary reports for Achane, Burns, Mayfield, Horn, Bosa and Etienne are included alongside historical usage. Burns' primary torn-ACL report resolves the previous absence flag. QB efficiency is shown for passers used in Week 4, including Bagent, Jalon Daniels and Kaliakmanis; it is not assumed to represent the next starter.
- Zay Flowers' YPRR remains UNVERIFIED because the prior route exposure anomaly lacks independent resolution. Khalil Shakir and Deebo Samuel still have provider/PBP receiving differences; their YPRR remains UNVERIFIED. Exceptions are saved in [week5-receiving-exceptions.json](week5-receiving-exceptions.json). Darren Waller's previously quarantined row stays excluded.
- The NFL Barkley story contains an inconsistent Week 3 reference while describing the Week 4 Rams loss and 2–2 record. The Week 4 injury roundup and game results establish the game chronology; the new hamstring and Bigsby surgery updates retain their article date.
- NFL schedule objects retain a stale top-level `SCHEDULED` status for completed Week 4 games. Their game summaries show `FINAL`, and all summary scores agree with fresh PBP. The audit uses the final summaries and visible results, not the stale top-level status.
- The ancillary nflverse schedule CSV could not be downloaded after two attempts. The complete official NFL schedule objects provide opponent, ET time, venue and neutral-site designation instead; this did not block the refresh.
- Remaining Week 5 practice/designations, actives, game-specific pressure and trench rates, opponent-adjusted efficiency, market and weather remain pending or UNVERIFIED. Use replacement-player or league-average priors where appropriate during subsequent matchup analysis.

## Reproducibility

`fetch_week5_sources.py` captures sources without editing profiles. Captures are immutable: a re-fetch never replaces different bytes (new content gets a batch-specific name), a failed re-fetch keeps the earlier capture only as an explicit `last_known_good`, each run's manifest is saved under its batch id, and the active manifest is replaced atomically. `build_week5_refresh.py` resolves every capture through the manifest, verifies its bytes and SHA-256, and stops on a failed or missing required capture; it validates source windows and writes evidence atomically without editing profiles. `apply_week5_refresh.py` copies the original active profiles/index once, renders the six sections and the index, writes the pre-registered hypotheses, converts the JSON, and audits the complete staged set before replacing the active files; [active-release.json](../active-release.json) then records every published file's hash with the evidence and source-manifest hashes. Reruns read the fixed Week 4 archive and never overwrite it. `audit_week5_profiles.py` independently recomputes records, ranks, PROE, dropbacks, receiving explosions and FTN counts, checks tempo play records, fixtures, archive hashes, source hashes (reporting failed context-only fetches such as `nflverse-games` instead of skipping them), labels, local links and the active release hashes.

## Addendum — October 7, 2026 regeneration

The 32 profiles, index and JSON were regenerated on October 7 from the **same** October 6 evidence and captures (the rebuilt evidence is identical to the published file). Before regenerating, a dry run confirmed that all 32 active profiles were byte-identical to the generator's output, so no manual edits were overwritten. The changes are the Section 0 two-part scorecard, the Section 5 baseline screening and pre-registered falsifiers, a pointer to `track_a_evaluator.evaluate()` in the gating flags, and JSON now bound to each Markdown hash with per-metric status, keys, windows and source references. Statistics, ranks, fixtures and availability text are unchanged. The audit passed on the staged set and again on the published set.
