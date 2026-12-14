# Source reconciliation — October 19 preseason captures

Reviewed 2026-10-21. Evidence cutoff remains 2026-10-19. No newer games, injuries or lineups were fetched.

The independent check found genuine upstream disagreements, not only display rounding. All dashboard/log player GP match; player count rates nonetheless differ in the fields listed below. Team GP also match, while six advanced-dashboard eFG% values disagree with team-game FGM/3PM/FGA calculations. The captures were seconds apart; no source revision explanation or authoritative correction was available. The cause remains **UNRESOLVED**.

Profile per-game opportunity columns retain dashboard values; exact 3PM/3PA totals retain their separate game-log origin. Conflicted cells and affected team eFG% are marked †, with source-specific numerical alternatives beside each table. No endpoint is silently preferred as verified truth, and no average or range blends them. Unflagged count rates agree within 0.05 per game (one-decimal display tolerance), team eFG% within 0.0005 (three-decimal source tolerance). MPG is not equality-tested against integer-minute logs because its precision differs.

Do not use a conflicted rate as a resolved model input. The qualitative interpretation may discuss the common direction where both sources support it, but the numerical disagreement must remain attached. Rankings describe the advanced dashboard only; none is recalculated by mixing log and dashboard eFG%.

[Complete field-by-field comparison](support/source-discrepancies.csv) · [Raw capture provenance](EVIDENCE-LEDGER.md)

| Team | Players with one or more count conflicts | Conflicting player fields | Advanced eFG% dashboard / team-log calculation |
|---|---:|---:|---|
| BOS | 6 | 8 | agrees within source precision |
| BKN | 0 | 0 | agrees within source precision |
| NYK | 0 | 0 | agrees within source precision |
| PHI | 5 | 10 | 49.9% / 49.71% |
| TOR | 0 | 0 | agrees within source precision |
| CHI | 2 | 4 | agrees within source precision |
| CLE | 0 | 0 | agrees within source precision |
| DET | 0 | 0 | agrees within source precision |
| IND | 1 | 1 | agrees within source precision |
| MIL | 0 | 0 | agrees within source precision |
| ATL | 0 | 0 | agrees within source precision |
| CHA | 0 | 0 | agrees within source precision |
| MIA | 8 | 24 | 56.5% / 56.39% |
| ORL | 1 | 1 | agrees within source precision |
| WAS | 0 | 0 | agrees within source precision |
| DEN | 4 | 15 | agrees within source precision |
| MIN | 7 | 24 | 54.3% / 53.70% |
| OKC | 0 | 0 | agrees within source precision |
| POR | 7 | 22 | 58.8% / 57.31% |
| UTA | 6 | 16 | 53.4% / 53.59% |
| GSW | 8 | 25 | 53.9% / 53.82% |
| LAC | 0 | 0 | agrees within source precision |
| LAL | 0 | 0 | agrees within source precision |
| PHX | 1 | 3 | agrees within source precision |
| SAC | 0 | 0 | agrees within source precision |
| DAL | 0 | 0 | agrees within source precision |
| HOU | 0 | 0 | agrees within source precision |
| MEM | 0 | 0 | agrees within source precision |
| NOP | 0 | 0 | agrees within source precision |
| SAS | 0 | 0 | agrees within source precision |

Examples: Tatum AST 5.0 dashboard versus 5.50 log mean; Pritchard AST 9.0 versus 8.50; Jokić PTS 10.0 versus 10.60. These are not explainable by one-decimal rounding. Raw captures and generated historical data remain unchanged. Historical 2025-26 statistical tables are a separate release and were not overwritten to solve these preseason conflicts.
