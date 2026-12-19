# October 3, 2026 profile verification

Historical scripts are preserved in the [profile scripts archive](../../../../_archive/historical-research-2026/nfl/profile-scripts/); these notes describe the dated release, not an active refresh procedure.

All 32 active profiles retain the same completed regular-season Weeks 1–3 statistical window. Current coaching, depth-chart and injury information was checked October 3. Pittsburgh–Cleveland already played Week 4 on October 1; their profiles explicitly label that fixture as historical and give the current records separately. Do not include those Week 4 plays in the three-game league ranks.

## Completed

| Field | Coverage | Evidence |
|---|---:|---|
| PROE | 32 teams; 5,814 eligible plays | nflfastR `pass_oe`, recomputed from `pass` and `xpass` |
| Neutral game-clock tempo | 32 teams | Explicit custom filter; individual intervals retained |
| Four-man rush | 32 teams; 3,498 usable defensive dropbacks | FTN Data via nflverse; each team's coverage disclosed |
| Explosive receptions, 20+ yards | 118 retained player rows | Saved PFR box/PBP captures cross-checked against fresh nflverse PBP |
| Dropback denominator | 96 team-games; 3,522 formula dropbacks | Attempts + sacks + scrambles; raw pass flags and spikes separately saved |
| Coaching staff | All 32 teams | Current official staff pages; TB lists no separate DC |
| Offensive line and QB depth | All 32 teams checked; 159/160 first-listed OL slots populated | New England RG first slot blank; Houston image visually transcribed |
| Injury report | All 32 teams | NFL practice and game-status table captured October 3 |

Machine-readable calculations and play IDs: [oct3-refresh-evidence.json](oct3-refresh-evidence.json). The [refresh audit](../../../../_archive/historical-research-2026/nfl/profile-scripts/audit_oct3_refresh.py) checks current profile values against independent aggregates from saved source records. Existing EPA/rank and structure checks remain in [audit_week3_profiles.py](../../../../_archive/historical-research-2026/nfl/profile-scripts/audit_week3_profiles.py).

## Source captures and reproducibility

- [nflverse play-by-play](https://github.com/nflverse/nflverse-data/releases/tag/pbp): `nflverse-pbp-2026-10-03.csv`; source URL, UTC retrieval time and SHA-256 in its `.metadata.json` sidecar. Contains 49 games, of which 48 are Weeks 1–3. The pre-existing temporary download was not altered.
- [FTN Data via nflverse](https://github.com/nflverse/nflverse-data/releases/tag/ftn_charting): `ftn_charting_2026.csv`. Release metadata and available assets are preserved in `ftn-release-metadata-2026-10-03.json`. FTN attribution retained; this is a distinct charting provider, not Sharp.
- [NFL injury report](https://www.nfl.com/injuries/): `nfl-injuries-week4-2026-10-03.html`, with source URL, UTC retrieval time and hash sidecar. Blank game status is reported as blank, never converted to “active.” Monday final designations may still change. Sunday game-day inactive lists are not yet available at this capture.
- Official staff and depth-chart HTML: `official-<team>-coaches-2026-10-03.html` and `official-<team>-depth-2026-10-03.html`; source manifest `official-pages-2026-10-03.json`. Chicago's staff URL is `/team/coaches/`. Houston's official page embeds [this chart image](https://static.clubs.nfl.com/image/upload/texans/tzlxyt90g3ccnnikdguu), saved as `official-hou-depth-2026-10-03.png`; image itself dated September 29. Depth charts are team-published **unofficial listings**, not confirmed game-day starters.
- PFR Weeks 1–2: `pfr-week1-2-player-map.tsv`, `pfr-week1-2-explosive-plays.tsv` and the game-source index. Week 3: `pfr-week3-receiving-catches-2026-10-02.psv` and its game-source index. Explosive counts are matched by team and player name, then reconciled to nflverse player IDs; explicit name aliases handle Mi.Wilson, Bi.Robinson, Jadarian Price and Chig Okonkwo.
- Pre-edit profiles: `../archive/week-4/pre-oct3-refresh/`. The enrichment scripts read this fixed baseline so reruns do not compound edits. Original week-3 archives are untouched.

## Definitions

**PROE:** arithmetic mean of `pass_oe` across valid `pass`/`run` play types with a model value, excluding two-point attempts, kneels and spikes. Units are percentage points. Every included value is checked against `100 × (pass − xpass)`, following the [nflfastR expected-pass definition](https://nflfastr.com/reference/add_xpass.html). This is all-situation PROE, not neutral-situation PROE. The Jacksonville illegal-forward-pass row (`2026_01_CLE_JAX`, play 708) is flagged as `pass=1` but `qb_dropback=0`; using `qb_dropback` to reconstruct the published model value would fail on that row. Its nflfastR model value is retained for PROE, but it is not an official attempt, sack or scramble for the denominator below.

**Team dropbacks:** per game, keep non-deleted `pass`, `run` or `qb_spike` plays and exclude two-point conversions. Count statistical pass attempts, sacks, and QB scrambles. nflfastR's `pass_attempt` flag also marks sacks, so attempt count must exclude rows with `sack=1` before adding sacks back. This formula includes 14 statistical spike attempts; a route provider may exclude those and require the non-spike denominator instead.

Raw `pass == 1` is **not** an interchangeable denominator in this file: 3,751 flags include 229 no-play rows and 13 two-point attempts, plus the illegal-forward-pass exception. It omits the 14 spike attempts. Thus `3,751 − 229 − 13 − 1 + 14 = 3,522`. Every team-game's raw count, attempts, sacks, scrambles, spikes and formula total is saved. A routes numerator must cover the same team, games and eligible-play rules; do not combine an active-game Sumer numerator with a full three-game nflverse denominator and call it verified route share.

**Neutral tempo:** mean positive game-clock difference between immediately adjacent PBP rows that are both live pass/run plays, on the same offense/drive/quarter, in quarters 1–3, with score differential within eight points and more than two minutes remaining in the half. Exclude two-point plays, timeouts, spikes and kneels; retain differences from 1 to 60 seconds. Administrative or penalty rows between snaps break the pair. Both endpoints must satisfy the filter. This estimates game-clock snap intervals conditional on that sample; it is not wall-clock duration, all offensive plays divided by time of possession, nor Sharp's play-clock time consumed. The profile labels the custom definition and sample size, and the evidence file lists every interval.

**Four-man rush:** FTN `n_pass_rushers == 4` divided by joined defensive statistical dropbacks with a positive reported rusher count, excluding spikes and two-point plays. Zero/missing rusher counts are not silently treated as genuine zero-rush calls; they are excluded and disclosed. The base is 3,508 non-spike dropbacks, with 3,498 usable charting rows. This is a charted-sample rate, not a reconstructed Sharp blitz/no-blitz metric. Do not take `1 − blitz rate` as four-man rush share.

**20+ reception:** valid completed statistical reception with `receiving_yards >= 20`, excluding no-play and two-point conversion rows. Counts include an actual zero only when the player identity and receiving record reconcile. They are receptions, not targets, air yards or rushing explosives.

## Route-share finding

The user's proposed numerator source was checked against the actual releases and [FTN charting dictionary](https://nflreadr.nflverse.com/articles/dictionary_ftn_charting.html). The public 2026 FTN file has play-level motion, play action and rusher counts, but no per-player routes-run array or count. The separate participation release currently stops at 2025. [The participation loader](https://nflreadr.nflverse.com/reference/load_participation.html) documents post-season publication for the FTN participation feed. Its [route field](https://nflreadr.nflverse.com/articles/dictionary_participation.html) describes only the primary receiver's route; `offense_players` merely identifies who was on the field. Participation is not proof that a player ran a route rather than blocked.

Accordingly, **all-player 2026 route share remains UNVERIFIED**. Verified denominators are now ready for a compatible numerator. Do not substitute offensive snap share or target-receiver route observations for routes run. Missing route-dependent YPRR also remains missing where no sound route count exists.

## Data corrections and remaining limits

- **Darren Waller / Miami:** removed the incompatible active usage row. No matching Weeks 1–3 PFR or nflverse receiving record exists in the captures, and the current official Miami depth chart does not list him. This does not establish why he is absent. Greg Dulcich was already in the table and remains, with 9 receptions for 90 yards and one 20+ catch. Waller's prior published row remains in the archive.
- **Deebo Samuel:** the old Sumer row reports 61 routes and 2.61 YPRR, implying about 159 yards, versus 79 receiving yards in both saved PFR and nflverse evidence. His YPRR is now explicitly UNVERIFIED; no incompatible route numerator is used.
- **Zay Flowers:** the provider's 25 routes / 234 yards implies 9.36 YPRR, but the route exposure remains anomalous and independently unreconciled. YPRR is explicitly UNVERIFIED rather than usable as a verified baseline. This does not prove the provider value is wrong.
- **Khalil Shakir:** cumulative PFR receiving yards are 94 versus nflverse 84, reflecting the previously documented Week 1 discrepancy. Both sources agree on eight catches and zero 20+ receptions. Only the explosive count is treated as reconciled; yardage disagreement remains disclosed.
- nflverse's historical coach labels conflict with current official pages for some teams (including Arizona, Atlanta and Buffalo). Staff verification uses official role listings, not PBP coach metadata.
- Names absent from a captured depth chart are flagged for current-role reconciliation; absence alone does not imply injury, release, retirement or a trade. Historical statistical rows remain historical.
- New England's official chart has a blank first RG slot and Walter Rouse in the second slot. The starting RG stays UNVERIFIED; the backup was not promoted by inference.
- Missing personnel categories, provider-specific game EPA/falsifier details, route-dependent metrics, opponent-adjusted efficiency and unresolved four-game PFR pressure denominators remain explicitly UNVERIFIED. No missing value was replaced by zero.
- Market prices, weather and final active lists belong to the subsequent matchup run. Injury-driven QB changes require a replacement-player prior; a Week 1–3 starting-QB average is not the replacement's forecast.

The profiles are refreshed for conditional Week 4 matchup research. They are not certified complete tracking datasets, and no projections or bets were generated in this pass.
