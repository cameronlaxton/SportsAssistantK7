# NFL team ratings (team-strength prior, opponent-adjusted)

Built 2026-10-11 to fix the spread compression found in the Week 5 session: every NFL
favourite that failed the margin anchor (CIN, HOU, NE, MIN, WAS) was projected shorter than
the market. The cause was structural. `nfl_projection` kept 25% of a team's offensive EPA
gap and 15% of its defensive gap and put the rest on **league average**, because the model
had no team-strength prior to shrink toward. Four weeks of raw EPA cannot tell a good team
from an average one, so good teams were treated as average.

## Method

Code: `sports_sim/team_ratings.py` (math, no I/O) and `team_ratings_build.py` (captures, fit,
build). Data: free nflverse play-by-play and `games.csv`, captured through
`sources/ratings-source-manifest.json` with byte and hash checks.

1. **Play model.** EPA on each pass or rush play (regular season, no kneels or spikes) =
   league intercept + offense rating + defense rating + home edge. Fitting all teams at once
   adjusts each rating for the opponents it faced.
2. **Prior.** Last season's end-of-season ratings, pulled toward average:
   `prior = rho * last_season`. The 2026 prior is built from 2025.
3. **Update.** Ridge regression centred on each team's prior, not on zero.
   `lam` is the number of a team's own plays at which its data and its prior weigh equally
   (KBA 02's stabilisation constant).
4. **Points.** Margin and total are linear in the ratings; the coefficients are fitted on
   2025 results.

| Setting | Value | How it was set |
|---|---|---|
| rho_off / rho_def | 0.5 / 0.6 | 2025 walk-forward: before each week, predict every offense's EPA/play from the prior plus earlier plays (2024 prior) |
| lam_off / lam_def | 300 / 600 plays | same fit (offense trusts its own data about twice as fast as defense) |
| Points per EPA/play | 45.8 | 2025 walk-forward ratings regressed on results |
| Home field | 2.15 points | same regression |
| Total | 46.0 + 36.1 x (sum of both offense edges) | 2025 results |

The walk-forward error was lowest with the team prior. League average as the prior did
worse even at its best shrink setting, and worse again with heavy shrinkage (the old
approach). No market line was used to fit anything. Lines are used only for the checks
below.

## Results

Market = nflverse closing `spread_line`. "Current method" = raw EPA to date through
`nfl_projection` defaults, the method the note flagged. 2026 is held out: settings come
from 2024 -> 2025 only.

| | 2025 new | 2025 current | 2026 new (held out) | 2026 current |
|---|---|---|---|---|
| Games (weeks 2+, same set) | 256 | 256 | 63 | 63 |
| Correlation with market | 0.85 | 0.75 | 0.80 | 0.46 |
| Mean projected margin / market | 4.7 / 5.5 | 2.4 / 5.5 | 4.2 / 4.7 | 3.2 / 4.7 |
| Market 7+ games: model / market | 7.9 / 9.8 | 3.6 / 9.8 | 7.0 / 8.5 | 5.1 / 8.5 |
| Favourite shorter or flipped | 172 | 241 | 43 | 54 |
| Fails 2-point margin anchor | 119 | 180 | 31 | 45 |
| RMSE vs result (market) | 13.3 (12.5) | 13.8 (12.5) | 12.0 (12.0) | 12.6 (12.0) |

Scale check: regressing the market spread on the new model margin gives a slope of
0.97–1.00 in every part of 2025 and 0.90 on 2026 Weeks 1–4. The new margins are on the
market's scale. Some favourites will still come out shorter than the market. That is
expected for a calibrated model that knows less than the market, and it is no longer a
built-in lean.

## Week 5 (ratings before week 5, Oct 6 capture; lines from games.csv as of Oct 11)

Home margin: + = home favoured. The five games from the note are in **bold**.

| Game | Market | New | Current method | Prior only | New gap | Anchor |
|---|---|---|---|---|---|---|
| BAL @ ATL | +3.0 | −0.9 | −0.5 | +1.6 | −3.9 | fail |
| BUF @ LA | +3.0 | +3.5 | +0.8 | +5.6 | +0.5 | pass |
| CHI @ GB | −1.5 | −3.8 | −2.4 | +2.8 | −2.3 | fail |
| **CIN @ MIA** | −7.0 | −3.0 | −2.2 | +2.1 | +4.0 | fail |
| CLE @ NYJ | +2.5 | −1.4 | +2.0 | −2.0 | −3.9 | fail |
| DEN @ LAC | −3.5 | −1.1 | +0.4 | +1.7 | +2.4 | fail |
| DET @ ARI | −5.5 | −0.7 | +0.3 | −0.8 | +4.8 | fail |
| **HOU @ TEN** | −6.5 | −4.1 | +1.3 | −5.6 | +2.4 | fail |
| IND @ PIT | +3.0 | +0.8 | +1.7 | +0.3 | −2.2 | fail |
| **LV @ NE** | +3.5 | +4.0 | −0.3 | +8.9 | +0.5 | pass |
| **MIN @ NO** | −2.5 | −0.8 | −0.2 | +1.1 | +1.7 | pass |
| **NYG @ WAS** | +3.5 | +1.7 | +1.9 | +0.6 | −1.8 | pass (total fails) |
| PHI @ JAX (neutral) | +7.5 | +7.3 | +4.8 | +0.5 | −0.2 | pass |
| SF @ SEA | +3.0 | +0.3 | −1.1 | +5.5 | −2.7 | fail |
| TB @ DAL (played Oct 8) | +9.5 | +4.1 | +4.8 | −0.1 | −5.4 | fail |

Of the five games in the note, three now pass the margin anchor. HOU's gap went from 7.8 to
2.4, and CIN's from 4.8 to 4.0. Across all 15 games the average gap to the market fell from
3.3 to 2.6 points.

Most remaining failures involve a quarterback the ratings cannot see. `projections-*.json`
flags each one by comparing the listed starter with the 2025 starter (what the prior
reflects) and the 2026 starter (what this season's data reflects). Each is a lead to
investigate under the anchor rule, not an edge:

- **CIN @ MIA:** Burrow started only 8 of CIN's 17 games in 2025, so CIN's prior is mostly
  a Flacco/Browning offense. MIA starts Malik Willis; its prior is Tua's offense.
- **BAL @ ATL, CHI @ GB, TB @ DAL:** Huntley, Bagent and Jalon Daniels start instead of the
  quarterbacks the ratings reflect. Price these as QB scenarios. NYG @ WAS has the same
  issue (Winston for Dart) but passes the margin anchor.
- **CLE @ NYJ:** both teams start a different quarterback than in 2025.
- **SF @ SEA:** SEA has started Drew Lock since Week 2; its prior is Darnold's 2025 offense.
- **DET @ ARI:** only a weak QB reason: ARI's 2025 prior includes 5 Kyler Murray starts.
- **DEN @ LAC, IND @ PIT:** no QB reason in the data. Investigate before using the
  projection.

## Known gaps

- **QB changes.** The prior is a team prior. A separate carry-over for teams with a new
  starter did not help on 2025 (fitted value equal to the default), so it is not applied;
  the projections flag starter mismatches instead. A QB-specific prior is the next
  refinement (CIN shows why).
- **Totals.** The fitted totals match realised scoring (2026 average 46.1). The market has
  run about a point under realised totals in 2024–2026, so some total-anchor failures are
  that offset.
- **Anchor rate.** A public EPA model is about 2.5 points from the market on average, so
  roughly half of games will still fail a 2-point anchor. The anchor is doing its job.

## Data freshness

The Oct 3 play-by-play capture was taken Saturday morning, before Week 4's Sunday games. Its
Week 4 holds only Thursday's game, which is why the Colts' Week 4 game was missing. The Oct
6 capture is complete through Week 4. `build` now refuses a 2026 capture that is missing any
completed game before the target week. The Oct 6 capture does not have TB @ DAL (Week 5,
Oct 8), so Week 6 needs a new capture.

## Refresh (each week, after Monday night)

```bash
cd nfl_prediction_engine/team_profiles/2026/sources
python fetch_rating_sources.py nflverse-pbp-2026 nflverse-games
cd ../../..
python team_ratings_build.py build --week 6
```

Re-run `python team_ratings_build.py fit` only when the method changes or a season ends.
