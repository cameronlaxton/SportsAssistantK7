# NBA Qualitative Metrics

**Use this file for:** reading NBA team and player stats as evidence of tactical identity: the
context and game-plan half of an NBA analysis. Replaces the basketball half of the former KBA 04.

This file is about reading the numbers, not computing with them: describing *how* a team plays,
so a Matchup Thesis can name a mechanism and a falsifier. Player performance against the line
(recent form, situational splits, the minutes × rate projection) comes only from
`nba_game_logs.py` and `prop_research.py`; see `NBA-OPERATING-GUIDE.md` §3.

---

## 0. Principles

1. **Rate over counting.** Per-100-possession numbers, not per-game. Raw points per game mostly
   measure pace.
2. **Strip garbage time** where the source allows. Blowout minutes distort rotation and rating
   reads more in the NBA than anywhere else.
3. **Check the sample** against the stabilization points in
   `_core_kb/02-form-recency-and-stabilization.md`. Early-season ratings and 3-point percentages
   are mostly noise; shot *volume and location* stabilize much faster than shot *accuracy*.
4. **Stats describe outcomes, not schemes.** No box-score or advanced stat names a coverage. A
   label like "drop" or "switch-everything" needs a sourced scheme read or must be tagged
   UNVERIFIED (KBA 11, universal rule 3). Stats can make a scheme claim more or less plausible;
   they cannot establish it.

---

## 1. Team metrics and what they say about identity

| Metric | What it is | Identity read |
|---|---|---|
| Pace | Possessions per 48 minutes | Tempo preference; who controls the game's speed when styles clash |
| Offensive rating (ORtg) | Points scored per 100 possessions | Overall offensive quality, the anchor for "is this style working" |
| Defensive rating (DRtg) | Points allowed per 100 possessions | Overall defensive quality |
| Net rating | ORtg − DRtg | Best single summary of team quality |
| eFG% | (FG + 0.5 × 3PM) / FGA | Shot quality and shot-making combined |
| TOV% | Turnovers per possession | Ball security vs. risk appetite |
| ORB% | Offensive rebound share | Second-chance volume; may or may not reflect a deliberate crash-vs-retreat choice |
| FT rate | FTA / FGA | Foul-drawing; does not say where the fouls came from (drives, post-ups, bonus) |
| 3PA rate | 3PA / FGA | Shot-diet philosophy; stabilizes fast; does not split corner from above-the-break |
| AST% | Share of made FGs that were assisted | Finishing off passes vs. self-created makes; not a measure of pass volume |
| Opponent Four Factors | The same factors allowed | What the defense concedes; opponent 3PA share does not locate shots or identify a coverage |

The classic Four Factors weights (roughly 40/25/20/15 for shooting, turnovers, rebounding, free
throws) are a historical heuristic, not fixed present-day shares. Don't cite them as precise.

Units: the data files render rates as percentages (eFG% 55.3%) and labels the two ratios (FT rate
0.207). Per-game counts are labeled `/g`. Points per possession is a raw value (1.10), never a
percentage.

**League reference `[drifts]`:** ORtg around 114–117, pace around 98–100 possessions per 48. Verify
current-season values; these have moved substantially over the last decade. Prefer league ranks
computed from the current table over these priors.

---

## 2. Mapping metrics to the four profile sections

The NBA team identity (`team_profiles/<season>/<team-slug>.md`, written per
`NBA-OPERATING-GUIDE.md` §2 from the generated `data/<team-slug>.md`) has four core sections. Each claim in
them should cite the metric behind it and say how strong the inference is.

**Offensive Philosophy** — pace, 3PA rate, FT rate, AST%, ORB%, and play-type mix where available
(transition, pick-and-roll, isolation, spot-up). Write these as hypotheses with an alternative.
Example: high pace + high 3PA rate + high AST% is *consistent with* a spread, read-and-react
offense, but transition volume or a single high-assist initiator can produce the same numbers.
Low AST% + high isolation frequency is consistent with star-driven self-creation, or with a thin
roster forced into late-clock possessions.

**Defensive Scheme** — DRtg, opponent eFG%, opponent 3PA rate, opponent FT rate, forced TOV%,
defensive rebounding. Example read: low opponent FT rate with high opponent 3PA rate is
*consistent with* a paint-protecting, contain-first defense, but does not prove a drop coverage.
Tag the coverage label UNVERIFIED unless a source names it.

**Key Rotation** — minutes, usage, and games played by player. Who the offense runs through, who
closes games, and how thin the rotation is. Usage concentration is where injury ripple effects
come from (`_core_kb/03-injury-lineup-and-situational-context.md`).

**Exploitable Weaknesses** — a quality metric, play-type efficiency, or personnel gap where the
team is meaningfully below average, paired with an opponent type that attacks it. State the
magnitude and the sample. A style rank is not a weakness by itself: a 30th-ranked pace can be a
deliberate choice. Every weakness needs a falsifier: the observable that would show it is not real
or has been fixed.

**What this data cannot answer:** the closing lineup, shot location (rim vs. corner vs.
above-the-break), coverage type, and on/off effects. Say "unknown" rather than infer them, or
cite a web source that answers them. (Free nba_api sources that could be added to the update:
shot locations, five-man lineups, on/off splits.)

---

## 3. Traps

- Raw points per game (pace-confounded).
- Short-sample 3-point percentages, for or against. Opponent 3P% in particular is mostly luck;
  opponent 3PA *rate* is the defensive signal.
- Strength of schedule in the first six weeks.
- Ratings that include garbage time.
- Last season's identity after a coaching change or major roster turnover. Prior-season stats
  describe a team that may no longer exist; say so explicitly.
