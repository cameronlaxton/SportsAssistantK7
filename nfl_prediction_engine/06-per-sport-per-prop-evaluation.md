# KBA 06 — Per-Sport, Per-Prop Evaluation

**Use this file for:** evaluating any specific bet type. Section 1 is the general recipe that works
for any prop in any sport; sections 2 onward are the sport-specific reference tables.

---

## 1. The general prop recipe

Every prop, in any sport, is judged by how actual production compares with the line, then by
whether the game context says it should repeat. The tagged game logs (`nfl_game_logs.py` or
`nba_game_logs.py`) and `shared/prop_research.py` compute steps 2–4; see
`shared/PROP-RESEARCH.md`.

1. **The line.** Exact market, side, line, book and time seen; alternates with their prices.
2. **Recent form.** Last 5, last 10, season and current role: games, average, median, range and
   over / push / under against the line.
3. **Similar situations.** Same opponent, prime time or national TV, home/away, division, rest or
   back-to-back, spread role (expected script), same QB, with/without a key teammate, similar
   defenses. Show the sample size beside each and weigh it by whether the reason it should repeat
   still holds.
4. **Opportunity and projection.** The volume behind the production (minutes, snaps, routes,
   targets, carries, pass attempts) and a code-computed projection:

   ```
   projection = volume × rate × context
   ```

   Volume is the dominant term and the most common source of error. Rates are far more stable
   than totals (KBA 02). Context multipliers (opponent, pace, weather, script, teammate absences)
   need a stated reason. Compare the projection with the line, beside the windows above.
5. **Context and game plan.** Scheme, how the defense treats this role, injuries and usage
   redistribution, expected script from the spread and total, weather, rest (KBA 03, 07).
6. **The call.** Strong / solid / lean / pass, the strongest counterargument, and what would
   change the view.

**Optional price math (only when the user asks).** Choose the distribution and its width (KBA 05
section 5), compute P(over) = 1 − CDF(line | projection, sd), compare with the devigged line
(KBA 01) and, for NFL, run `track_a_evaluator.evaluate()`, which prices win/push/loss at the exact
line. Report the result beside the performance read, never in place of it.

**The two questions that catch most bad prop bets:**
- *Is the volume assumption still true?* (rotation change, injury, blowout risk, pitch count)
- *Has this line already moved to reflect what I just discovered?*

**Structural facts about props `[approx]`:** hold runs 6–12% versus ~4.5% on sides, prices vary
much more between books (so line shopping matters more), limits are low, and books restrict
winning prop bettors quickly. Props are softer *and* more expensive; the two partly cancel.

---

## 2. NBA

**Game markets:** see KBA 05 section 2. Inputs are ORtg, DRtg, pace.

| Prop | Distribution | Primary drivers | Key context checks | Common traps |
|---|---|---|---|---|
| Points | Normal (sd ≈ 8–9 at a 25 mean) | Minutes × usage × true shooting | Blowout risk, opponent pace and defensive rating, teammate absences | Using last-5 scoring averages; ignoring that starters sit in blowouts |
| Rebounds | Negative binomial (sd ≈ 0.45 × mean) | Minutes, opponent and own shooting percentage (misses create boards), pace, competition from teammates | Is the other big out? Opponent's eFG% — good shooting teams create fewer defensive rebounds | Treating rebounds as pure minutes; ignoring rebound competition |
| Assists | Negative binomial (sd ≈ 0.50 × mean) | Usage as a creator, teammates' shooting, pace | Is the primary ball handler out (creates a bump)? Are the shooters cold? | Assists depend on *teammates making shots*, a variance source outside the player's control |
| 3-pointers made | Poisson / binomial (sd ≈ 1.3–1.6) | Attempts × 3P% | Use season and career 3P%, never a hot 10-game stretch | Very high relative variance; a 2.5 line is close to a coin flip for most shooters |
| Points + rebounds + assists | Simulate jointly | All of the above | Component correlations are not zero; simulate rather than summing | Adding the three separate distributions' variances incorrectly |
| Steals + blocks | Poisson, very low mean | Role, opponent style | Effectively unpredictable | High hold on an essentially random outcome; skip |
| Double-double | Joint threshold probability | Correlated point/rebound/assist thresholds | Minutes floor | Cannot be computed as a product of two independent probabilities |

**Blowout risk is the NBA-specific factor** that most affects prop overs. On a spread of 12+, star
minutes are materially at risk in either direction of the blowout. Always check the spread before
taking a star's over.

---

## 3. NFL

**Game markets:** EPA-based projections, Normal model, margin sd 13.5. Respect key numbers 3 and 7:
the continuous Normal has no push mass (whole-number spreads and totals PASS), and the key-number
distribution in `nfl_spread_cover_prob` is diagnostic-only until it is calibrated (KBA 05 §2).

All NFL props settle on whole numbers: price over/push/under with `prop_over_under_push`, and pass
`settlement="integer"` for Normal or lognormal approximations (KBA 05 §5.4). Families below are
starting points; the player's game-log residuals, zero games and role decide (KBA 05 §5.1).

| Prop | Distribution | Primary drivers | Key context checks | Common traps |
|---|---|---|---|---|
| Passing yards | Normal (sd 60–75) for a starter with a stable role | Expected attempts × yards per attempt | **Game script**: favorites throw less late; underdogs throw more; injury exit / benching risk adds a low-yardage tail | Projecting attempts from season average rather than from this game's expected script |
| Rushing yards | Lognormal (sd ≈ 0.50 × mean) for an established workload; mixture with a low/zero-usage branch otherwise | Expected carries × yards per carry | Game script (favorites run more late), goal-line role, opponent run defense | Using a Normal distribution on a right-skewed stat; one 50-yard breakaway carries the whole distribution. A lognormal cannot produce zero or negative yards |
| Receptions | Negative binomial (sd ≈ √(1.3 × mean)) | Target share × team pass attempts × catch rate | Slot vs. outside role, shadow coverage | The most stable receiving prop; least affected by variance |
| Receiving yards | Lognormal (sd ≈ 0.65 × mean) for an established role; mixture with a zero-catch atom for volatile roles | **Targets × catch rate × yards per reception** (equivalently targets × yards per target) | Deep threats have enormous variance; possession receivers much less | Multiplying targets by yards per *reception* without the catch rate: 8 targets × 15 yd/rec is 120, but at a 60% catch rate the mean is 72. Treating a deep threat and a slot receiver with the same distribution shape |
| Anytime touchdown | Binomial / Poisson on scoring chances | Red-zone and goal-line touches, team implied total | Team implied total is the single biggest driver | Ignoring the implied total; a TD prop on a team projected for 16 points is a different bet than on one projected for 30 |
| Completions / attempts | Normal | Pace and game script almost entirely | Expected trailing/leading state | These are game-script props wearing a player's name |
| Longest reception, kicker points | High variance novelty | — | — | Heavy hold on high-variance outcomes |

**Game script is the NFL master variable.** Nearly every skill-position prop is downstream of
whether the team is expected to lead or trail. Derive expected script from the spread first, then
project volume.

---

## 4. MLB

**Game markets:** starting pitching dominates; total sd ≈ 4.6 runs, margin sd ≈ 4.2.

| Prop | Distribution | Primary drivers | Key context checks | Common traps |
|---|---|---|---|---|
| Pitcher strikeouts | Negative binomial (sd 2.2–2.6) | Expected batters faced × pitcher K% × opponent K% | **Expected innings** (pitch count limits, recent workload, bullpen state), opponent lineup K%, umpire strike zone, park | Ignoring expected innings; opponent K% varies enormously between lineups and is the most underweighted input |
| Batter hits | Poisson-ish, 3–5 PA | Expected PA × per-PA hit probability | Lineup position (drives PA), opposing starter, handedness split, park | Extremely high variance on a 0.5 line; small samples make "he's hot" meaningless |
| Total bases | Lognormal / custom | ISO, park HR factor, pitcher HR/9 | Handedness matchup, wind | Right-skewed; a single home run dominates the distribution |
| Home runs | Poisson, rare event | Batter barrel and fly-ball rate, pitcher HR/9, park factor, wind | Wind direction at the specific park, handedness | Ignoring park and wind, which can shift HR probability by 30%+ |
| Earned runs allowed | High variance | Pitcher quality, opponent offense, defense behind him | Bullpen inheritance rules | Small per-game samples make this near-noise |
| Outs recorded | Negative binomial | Manager tendency, pitch count, leash | Recent workload, bullpen availability | This is a managerial-decision prop more than a performance prop |
| RBIs / runs scored | Poisson, low mean | Teammates' on-base ability, lineup slot | — | Depends heavily on events outside the player's control |

**Three MLB checks that are genuinely underpriced:** opposing lineup strikeout rate (for K props),
the home plate umpire's strike zone (published daily), and bullpen availability after heavy usage.

---

## 5. NHL

| Prop | Distribution | Primary drivers | Key context checks | Common traps |
|---|---|---|---|---|
| Shots on goal | Negative binomial (sd ≈ 0.55 × mean) | Ice time, role, team shot volume, opponent shot suppression | Power-play unit, defenseman point shots | One of the more stable and modelable hockey props |
| Points (G+A) | Poisson, low mean | Ice time, power-play unit, linemates | PP1 vs PP2 is a large difference | Line and PP-unit changes invalidate history |
| Goals | Poisson, rare | Shot volume × shooting % | Regress shooting % hard toward career | Recent shooting percentage is nearly all noise |
| Goalie saves | Negative binomial | **Opponent** shot volume, own team's shot suppression | Confirmed starter; team quality | Counterintuitive: a *bad* team's goalie is the saves-over candidate, because he faces more shots. Also, if his team dominates, saves go down even in a win |
| Blocked shots | Negative binomial | Role, opponent shot volume, defensive-zone time | Defensemen on bad teams block more | Same inverted logic as saves |

**The inverted-quality insight** (saves and blocks rise with your own team's *weakness*) is the
most useful non-obvious idea in hockey props.

---

## 6. Soccer

| Prop | Distribution | Primary drivers | Key context checks | Common traps |
|---|---|---|---|---|
| Match result / totals / BTTS | Read from the Dixon-Coles score matrix (KBA 05 §4) | Attack and defense strengths, home advantage | Rotation ahead of midweek fixtures | Draw probability outside 22–30% means a broken model |
| Shots / shots on target | Negative binomial | Role, team dominance, game state | Set-piece and penalty duties | Game state: a leading team takes fewer shots |
| Cards | Poisson | **Referee card rate**, player foul rate, fixture intensity | Referee assignment is the dominant variable, by far | Ignoring the referee, which swings card expectations more than any player factor |
| Corners | Negative binomial | Attacking style, crossing frequency, game state | Trailing teams generate more corners | — |
| Anytime goalscorer | Poisson from expected goal involvement | Expected minutes, shot volume, penalty duty | **Is he the penalty taker?** | Penalty duty is a large and frequently overlooked probability boost |

---

## 7. Tennis

Point-level simulation is unusually tractable here: serve and return win percentages feed a
game → set → match Markov chain.

| Market | Approach | Key context |
|---|---|---|
| Match winner | Surface-specific Elo, plus serve/return simulation | Surface is decisive; a clay specialist's grass form is a different player |
| Total games | Derived from both players' hold percentages | Two big servers produce more games and more tiebreaks |
| Set betting / handicaps | From the same simulation | — |
| Live / in-play | Momentum is mostly noise; the market moves fast | — |

**Traps:** head-to-head records (small, stale samples, heavily overweighted by the public); ranking
instead of surface-adjusted rating; ignoring fatigue late in a tournament and retirement risk in
best-of-five.

---

## 8. Golf

| Market | Hold `[approx]` | Verdict |
|---|---|---|
| Outright winner | 20–40% | Avoid. 100+ contenders and enormous hold |
| Top 5 / 10 / 20 | 12–20% | Better; still expensive |
| Make the cut | 6–10% | Reasonable |
| 2-ball / 3-ball matchups | 4–8% | **Best value**; the same analysis at a fraction of the hold |

**Drivers:** strokes gained components over a 24–50 round window, course fit (driving distance
premium, rough severity, green complexity), field strength. SG: Approach is the most predictive
component; SG: Putting is the noisiest and regresses hardest, so fade "hot putter" narratives.

**The wave edge:** in windy conditions, morning and afternoon tee times can face materially
different courses. Forecast-driven wave analysis is one of the few genuine recreational edges in
golf, and it is available before the market fully adjusts.

---

## 9. MMA and boxing

| Market | Approach | Key context |
|---|---|---|
| Moneyline | Style matchup, striking and grappling rates, durability | Age (sharp decline from the mid-30s in MMA) |
| Method of victory | Fighter finish rates conditioned on style matchup | Opponent's durability history matters as much as the finisher's rate |
| Round props | Very high variance | Only bet with a strong stylistic read |
| Go the distance | Combined finish rates | Both fighters' finish *and* being finished rates |

**Traps:** overall win-loss records (opponent quality varies wildly), highlight-reel reasoning,
tiny career samples. **Underrated:** short-notice replacements, weight-cut history, and long
layoffs — all frequently decisive and poorly modeled by the public.

---

## 10. Cross-cutting prop principles

1. **Volume before rate.** Most bad prop bets are volume errors: minutes, snaps, plate appearances,
   innings.
2. **Game script drives NFL; blowout risk drives NBA; expected innings drive MLB pitching.**
3. **Public over-bias exists on star players' overs.** Books shade those lines; the value, when it
   exists, is more often on unders in heavily bet markets.
4. **Alternate lines usually carry worse effective vig** than the main line. Check the implied hold
   before taking one.
5. **Correlated same-game legs need the copula treatment** (KBA 05 §6), and even then the hold
   usually makes them a bad bet.
6. **Line shop harder on props than on sides.** Prop prices vary far more between books, and a
   half-point on a prop line is often worth more than the price difference.
