# NBA opening-season profile build — verification

Validated: 2026-10-21T11:21:29.154632-04:00 (America/Indianapolis). Evidence cutoff: **2026-10-19**, 12:10–12:12 ET. No October 21 live availability, opening-night lineup or regular-season update was fetched. Profiles are a completed preseason preparation release, not current post-opening advice.

## Result

**artifact checks passed with unresolved upstream data warnings.** 0 artifact failures; 153 player count-field disagreements and 6 team eFG% disagreements remain explicitly unresolved. Source conflicts are not passed statistical equality checks. All numerical conflicts are preserved source by source in the [reconciliation](SOURCE-RECONCILIATION.md) and [complete comparison](support/source-discrepancies.csv); affected profile values carry † and numeric alternatives.

## Evidence checks

- 30/30 identities revised across six batches of five; all six required identity sections, October 21 review dates, October 19 evidence cutoff, countercases/falsifiers and retained opening checks verified.
- 210 displayed preseason values/ranks checked against the advanced dashboard with a 30-NBA-team population and explicit rank directions/ties. London is excluded from rank population; its Portland exhibition remains in the full sample. Six conflicting eFG% values retain their dashboard ranks only, with team-log alternatives beside the table.
- 577 player dashboard rows compared with game-log GP and six count means. GP agrees throughout; 3309 count means agree within display rounding. Count differences beyond rounding are disclosed rather than silently blended or attributed to an unverified source revision.
- 309 selected opportunity rows checked against current roster IDs and source-specific rates; exact three-point totals verified against game logs. 71 displayed per-game cells carry unresolved-source markers and numeric alternatives.
- 48 no-appearance current-roster rows preserve blank rates; actual logged zeros remain zero, including Durant’s two-game zero-rebound sample. Integer-minute logs do not verify decimal dashboard MPG; this precision limit is stated.
- All historical tables match the preserved generated release. All 39 prebuild hashes match: generated team data, updater state, schedule/changes and six raw preseason captures remain unchanged.
- 333 local links/anchors checked, including all 30 index links, source ledger and supporting tables.

## Scope of validation

The authoring pass read the old identities and generated data by division, reconciled the dated reporting handoff and revised all 30 teams. Source attribution, coach/roster capture dates and historical versus preseason windows remain separate. Coverage claims without a dated observation are UNVERIFIED; newly appointed coaches’ intent is not represented as executed frequency. No forecast, pick, probability or value calculation was added.

The initial October 19 audit is retained in [its original result](verification-initial-20261019.json). It revealed the upstream count conflicts and missing final-document links. The current audit repairs the artifact issues and verifies disclosure; it does not claim the raw sources now agree. Full paywalled/inaccessible leads were not used as affirmative current facts. Injury/status reporting remains effective as of its dated October 19 cutoff and requires a new report before live use.

No engine/projection logic changed, so engine tests were not required. [The focused evidence/artifact verifier](verify_build.py) is reproducible from this dated directory. Root/season freshness regeneration is recorded separately in [FRESHNESS-VERIFICATION.md](FRESHNESS-VERIFICATION.md).
