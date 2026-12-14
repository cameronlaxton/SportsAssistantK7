# Washington at San Francisco — October 19, 2026 (MNF, 8:15 PM ET, Levi's Stadium)
Research cutoff 2026-10-19 12:30 EDT (16:30 UTC). Prices rechecked 12:28 EDT, unchanged.

## Analyst conclusion
No side and no total. The ratings model leans SF −7.5, but the lean is mostly two inputs the ratings cannot see: Mike Evans' availability (and Deebo Samuel being out), and a Washington offense rating that still carries a backup-QB game. The props below are leans, not model-qualified bets.

## Game market (FanDuel, captured 16:16 UTC; DraftKings via ESPN agrees: SF −7.5, 51.5, SF ML −395)
| Quote | Model raw | Devig fair | Shrunk (w=0.25) | Edge | EV/unit | Verdict |
|---|---:|---:|---:|---:|---:|---|
| SF −7.5 −105 | 61.8% | 48.8% | 52.1% | +3.2 pp | +0.017 | PASS |
| WAS +7.5 −115 | 38.2% | 51.2% | 47.9% | −3.2 pp | −0.104 | PASS |
| Over 51.5 −112 | 52.5% | 50.5% | 51.0% | +0.5 pp | −0.035 | PASS |
| Under 51.5 −108 | 47.5% | 49.5% | 49.0% | −0.5 pp | −0.056 | PASS |

Projection (ratings before Week 6, 2026 Weeks 1–5, 2025 prior): SF 31.9, WAS 20.3, margin SF −11.6, total 52.2. The margin fails the 2-point anchor by 4.1; the total passes (+0.7).

Why the margin gap, and why it is not an edge:
- WAS QB mix. Washington's 2026 offense includes a Kaliakmanis game (−0.31 EPA/QB play on 36 dropbacks). Dropping Washington's Week 4 offense cuts the projection to SF −10.3 and flips the evaluator's spread decision. Daniels started 3 of 5 games (98 dropbacks); nflverse `games.csv` wrongly lists him as the Week 3 starter.
- SF receivers. Evans (24.8% target share, 43% of air yards, 6 of SF's 20+ yard catches) did not practice all week; Deebo (14.6%) is OUT. The team rating was built with both.
- Including Week 6 Sunday games changes nothing material (SF −11.6 / −10.4 with the QB adjustment).
Evaluator PASS reasons for SF −7.5: anchor fail, 13-point disagreement without a review, Evans unconfirmed, decision flips under the QB scenario.

## Props (FanDuel, captured 16:16 UTC, rechecked 16:28 UTC)
| Rank | Selection | Price | Analyst | Model (evaluator) |
|---|---|---|---|---|
| 1 | Jayden Daniels rushing yards over 37.5 | −113 | Lean | PASS: forecast 43.1 (lognormal) → 50.6% vs 50.0% fair, edge +0.1 pp |
| 2 | Jayden Daniels passing yards under 210.5 | −113 | Lean | PASS: forecast 190.5 (normal SD 65) → 62.1% vs 50.0%; 12-point gap needs a review; Diggs unconfirmed; EV −0.001 after shrink |
| 3 | Christian McCaffrey receptions under 4.5 | −102 | Conditional lean: only if Evans is active | PASS: forecast 4.31 (negbin) → 57.7% vs 46.9%; Evans unconfirmed; 10.8-point gap; EV −0.018 after shrink |
| — | George Kittle receiving yards 66.5 | −113/−113 | Watch, no side | PASS both scenarios; his 2026 outcomes are bimodal (12, 24 vs 70–82) and the lognormal misdescribes them |
| — | Rachaad White rushing yards 44.5 | −113 | Avoid | Not evaluated; about 11 carries at about 4.0 yd/carry lands on the line |

Production support (nflverse PBP; last 10 WAS/SF appearances):
- Daniels rushing: 104, 69 (partial game), 31, 16, 51, 36, 53, 39, 17, 71. Over 37.5 in 6/10; 2026 3/3 at 30+.
- Daniels passing: 199, 96 (partial), 164, 78, 153, 156, 211, 231, 200, 233. Over 210.5 in 3/10.
- McCaffrey receptions: 3, 3, 4, 4, 5 in 2026 (5+ in 1/5); last 10: 5+ in 3/10. 2026 targets are 5.0 a game against 7.6 in 2025.

Forecast assumptions (uncalibrated baselines):
- Daniels carries 7.3 × 5.9 yd/carry (pooled 2025–26, excluding the 104-yard game). Sensitivity: 2025-only rate gives about 39, raw sample mean 48.7.
- Vacated SF targets (Deebo, plus Evans if out): half go to replacement WRs, half are split by the remaining 2026 target shares. This is an assumption, not a measured value.

## Critical inputs at cutoff
- QBs: Purdy (not on the report), Daniels (FP all week, no designation): confirmed starters pending inactives.
- SF: Evans QUESTIONABLE (DNP Thu/Fri/Sat; ribs and Achilles; secondary report says game-time decision). Deebo, Bosa, Sigle and Wallow OUT. Kirk, Halton, Stout, M. Williams and Neal QUESTIONABLE.
- WAS: Croskey-Merritt, Mariota, Omenihu and Jean-Baptiste OUT. Diggs QUESTIONABLE. McLaurin has no designation after a limited week. McNichols activation decided Monday.
- Weather: NWS 58–64°F, NW 7–13 mph, 0–1% precipitation. Not a factor.

## Files
`game_eval.py` → `game_evaluations.json`; `ratings_scenarios.py` → `ratings_scenarios.json`; `game_logs.py` → `game_logs.json`; `build_prop_input.py` → `prop_research_input.json` → `prop_research.json` / `.md`; raw market and weather captures in `market/`.
