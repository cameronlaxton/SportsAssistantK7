# Week 6 Monday-night profile refresh — October 19, 2026 (WAS @ SF)

Historical scripts are preserved in the [profile scripts archive](../../../../_archive/historical-research-2026/nfl/profile-scripts/); these notes describe the dated release, not an active refresh procedure.

Scoped refresh of the two teams playing Monday night: San Francisco 49ers and Washington Commanders. The other 30 profiles remain on the October 7 Week 5 release. Both profiles now cover completed 2026 regular-season **Weeks 1–5**; Week 6 is their next game. No projections or picks are written into the profiles.

The previous active copies are preserved in [archive/week-5](../archive/week-5/) with a hash manifest; each was checked against `active-release.json` before copying. `active-release.json` keeps the Week 5 release for the other teams, replaces the four SF/WAS hashes, and adds a `supplements` entry naming this generator, its evidence hash and its source-manifest hash.

## Pipeline

| Step | Script | Output |
|---|---|---|
| Capture | `fetch_week6_mnf_sources.py` (capture_lib rules: immutable bytes, last-known-good on failure, per-batch manifest) | `week6-mnf-source-manifest.json` |
| Evidence | `build_week6_mnf_refresh.py` (every capture resolved and hash-verified through the manifest) | `week6-mnf-refresh-evidence.json` |
| Publish | `apply_week6_mnf_refresh.py` (archive → render → pre-register → convert/validate in staging → replace) | profiles, JSON, `week6-mnf-hypotheses.json`, `active-release.json` |

## Coverage and source windows

| Input | Coverage | Source/window |
|---|---|---|
| Results, records, Week 5 game EPA, PROE, tempo, dropbacks | SF 5 games, WAS 5 games | nflverse PBP captured 2026-10-19 (complete Weeks 1–5; Week 6 Sunday also present, 13 games) |
| Team EPA/success, ranks, personnel | 32 teams | Sumer, provider label 10-19-2026 09:23 AM EST. SF/WAS rows are Weeks 1–5; other teams include Week 6 Sunday, so league means and ranks mix five- and six-game samples |
| QB, rushing, receiving usage | SF/WAS | **nflverse PBP** (change from Week 5: Sumer player pages returned only the glossary; no player rows were server-rendered) |
| Route share, YPRR | — | UNVERIFIED (no all-player routes source) |
| Four-man rush | SF 5/5, WAS 5/5 games | FTN charting captured 2026-10-19 |
| Pressure, stuff, YBC, motion, coverage, blitz | 32 teams | Sharp tables captured 2026-10-19; **page states no sample window** (UNVERIFIED). Values changed from the September 29 capture |
| Staff, depth charts | SF/WAS | Official pages 2026-10-19; staff names revalidated; listings unofficial |
| Injury designations | SF/WAS | Official Week 6 reports (Thu/Fri/Sat practice, Saturday game status); both team pages list both clubs and agree row for row. Commanders Saturday status article (published 2026-10-17 13:04 ET) cross-checked for all four OUT players |
| Personnel news | Evans | Secondary report (FantasyPros, 2026-10-18) labelled as secondary |

## Definitions

Unchanged from [WEEK5-VERIFICATION.md](WEEK5-VERIFICATION.md) for nflverse game EPA (dropbacks include sacks/scrambles; designed runs exclude scrambles), PROE (all-situation nflfastR `pass_oe`), neutral game-clock tempo, dropback denominator and FTN four-man rush.

New in this refresh:

- **nflverse QB plays** = dropbacks + designed QB runs. `EPA/QB play` is labelled nflverse to separate it from Sumer's series; the converter records a warning that no Sumer QB row backs it.
- **Target share** = player targets / team targets on statistical pass plays (no two-point attempts). **Air-yard share** = player air yards / team air yards on targets.
- **Week 6 falsifier baseline** = play-weighted nflverse league mean over every completed 2026 game in the capture (EPA/dropback +0.0519 on 6,933 plays; EPA/designed run −0.0869 on 4,391 plays).

## Section 0 audit (Week 5 levers from week5-hypotheses.json)

| Team | Lever | Observed (nflverse) | Cutoff | Result |
|---|---|---|---|---|
| SF | Advantage: SF pass vs SEA | −0.136 EPA/dropback, 34 | ≤ +0.0703 contradicts | Triggered; directional component contradicted |
| SF | Risk: SEA pass vs SF | −0.300 EPA/dropback, 35 | ≤ +0.0703 downgrades | Triggered; exposure not realized |
| WAS | Advantage: WAS rush vs NYG | −0.052 EPA/designed run, 22 | ≤ −0.0745 contradicts | Not triggered; directional component supported |
| WAS | Risk: NYG pass vs WAS | +0.244 EPA/dropback, 60 | ≤ +0.0703 downgrades | Not triggered; exposure realized |

Mechanisms stay Inconclusive in every row. One game is not calibration.

## Exceptions

- nflverse `games.csv` lists Jayden Daniels as Washington's Week 3 starter; play-by-play shows only Marcus Mariota passing for Washington in Week 3. Play-by-play is used for QB attribution.
- Converter warnings: QB EPA lines have no Sumer row (expected after the source change); Sharp values are tagged "window UNVERIFIED".
- Sharp pages carry more than one table; the first 32-team table on each page is used.
- Root `MANIFEST.md/json` and `CURRENT.md` must be regenerated on the device (`python freshness_manifest.py`); this session could not run commands on the device.
