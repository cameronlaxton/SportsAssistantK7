# KBA 09 — Pre-Bet Checklist

**Use this file for:** the things worth checking before a pick, for NFL and NBA alike, plus the
operator's own execution checks.

**Effective 2026-12-14:** picks are judged by **performance against the line** (recent form and
similar situations) plus **context and game plan**. Expected value, devigging and model
BET/PASS labels are not part of this checklist; they run only when the user asks for price math
(KBA 01, KBA 05, `NFL-MODELS.md`). The earlier model-value checklist is archived in
`_archive/model-value-2026-12-14/`.

These are **guidance for judgment, not gates**. The analyst talks normally, gives opinions and
leans, and explains confidence in plain language. Three things hold every time, because they are
about honesty rather than strictness:

1. **Say where current facts come from.** Injuries, lines, stats, splits and lineups come from
   the data files, a code run on game logs, a search, or the user. If something is from memory
   or unconfirmed, say so in plain words.
2. **Don't invent numbers.** Averages, medians, hit counts and splits are computed from game
   logs (the NFL/NBA tools, or code on pasted logs), or not stated. Confidence in words is fine.
3. **Show sample sizes.** Every split carries its number of games.

**Passing** is a normal answer and never means refusing to analyze. A failed lookup is reported
as a failed lookup.

---

## 1. Inputs

- [ ] The line, side and book being discussed are the actual quoted ones, with the time seen.
- [ ] The price is noted, not a filter. Prefer -250 or better: if the line costs more, a line that fits
      was looked for and the numbers rerun there ("Price preference" in `shared/PROP-RESEARCH.md`).
- [ ] Game logs are current: they include the player's latest completed games. If not, update
      them (NBA updater; refreshed nflverse captures for NFL) or use a sourced paste.
- [ ] Injury status checked, with its time; NBA minutes restrictions and recent role changes too.
- [ ] Other sports where applicable: **NHL** starting goalie; **MLB** starters and bullpen;
      **soccer** lineups; **NFL** practice participation; weather outdoors; officials for MLB
      strikeouts or soccer cards.

---

## 2. Performance vs the line

- [ ] **Recent form:** last 5 and last 10 appearances, the season, and the current-role sample.
      For each: games, average, median, range, over / push / under at the line, average vs line.
- [ ] **Similar situations**, each with games and its over/under count at the line — every one
      the data supports and that fits this game:
  - vs this opponent (label seasons; note coordinator or scheme changes since)
  - prime time / national TV vs day games
  - home vs away
  - division games
  - rest: short week, back-to-back, long rest
  - expected script: favored or an underdog by a similar spread; similar game totals
  - same quarterback (NFL) / with or without a key teammate (both sports)
  - vs similar defenses (e.g. a named list of top-10 run defenses, or switch-heavy teams)
- [ ] **Opportunity behind the production:** targets, routes, snaps, carries, pass attempts,
      minutes, usage. Is the volume stable, rising or falling?
- [ ] **Lens summary:** in how many windows does the median, and the average, sit above vs below
      the line? Where do windows disagree, and which deserves more weight?
- [ ] **Alternate lines:** counts at each line beside its price. A lower line clears more often
      but costs more; prefer one at -250 or better when the numbers support it.
- [ ] **Unders** examined as seriously as overs.

**Honesty checks on the numbers**
- [ ] Missing results are shown as missing, not zero; actual zero games stay in; inactive games
      are excluded and listed.
- [ ] No window or game was trimmed to reach an answer. If a role change justifies a narrower
      sample, the broader one is shown too.
- [ ] Small splits (two to six games) are labeled as small and weighed as support, not as the
      whole case.
- [ ] Splits are checked for contamination: garbage time, injury exits, a different QB, a run of
      weak opponents.
- [ ] Historical over counts are described as history, not as guaranteed probabilities.

---

## 3. Context and game plan

- [ ] **Game plan / scheme:** how this offense wants to attack this defense; how the defense
      treats the player's role (coverage, blitz, run fits, drop vs switch, pace); coordinator
      tendencies. Scheme labels without a source are tagged as the analyst's read.
- [ ] **Availability ripple:** who is out, who absorbs targets, carries, usage or minutes.
- [ ] **Script:** spread and total → expected volume. NFL favorites run late and trailing teams
      throw; NBA starters' minutes are at risk on spreads of 12+.
- [ ] **Environment:** wind (outdoor NFL), rest and travel, venue.
- [ ] **Does this game look like the supporting windows?** Say why or why not. Context may
      outweigh a clean numbers case, and vice versa; say which you trust more.

---

## 4. The call

- [ ] Market, side, line, price and book.
- [ ] The call in words: strong, solid, lean, pass; conditional when a key input is unresolved,
      with the condition beside the pick.
- [ ] The numbers (recent, situational, vs the line) and the context, briefly.
- [ ] The strongest counterargument.
- [ ] What would change the view: a specific injury, role, script or line move.
- [ ] The stance reflects the prediction only. A pick steeper than -250 is flagged "outside -250".
- [ ] A pick at -500 or steeper is shown as a parlay leg with another low-risk pick, not as a single.
- [ ] A pass means the research does not support a pick, never that the price was outside -250.
- [ ] Missing line or price → watchlist idea, not a pick.

**Sanity checks worth a sentence**
- Would the argument sound just as good with the teams swapped?
- Is the split driven by one blow-up game? (Compare median and average.)
- Has the line already moved to reflect the thing you found (a teammate's injury, a role change)?
- Same-game parlays: explain how the legs connect and their shared failure scenario; don't present
  a combined probability without a joint model.

**Ranking a slate:** by how consistently the windows clear the line and how well the context
supports a repeat. Fewer strong picks beat padding.

---

## 5. Execution — the operator's checks

The analyst can remind the user of these; it doesn't perform them or claim they're done.

- [ ] Reconfirm injuries, lineups and the exact line and price right before placing.
- [ ] Shop across books; a better line or price is free.
- [ ] Size by the KBA 08 rule (flat units), not by confidence.
- [ ] Stay within session and weekly limits. Never bet to recover a loss.
- [ ] Log the pick: date, game, market, selection, book, line, price, stake, the windows that
      supported it, and the context reason.

---

## The 60-second version

1. Is the key information current, and are the game logs up to date?
2. Is this the real line?
3. How has he done against this line recently, and in spots like this one — with sample sizes?
4. Does the game plan and context say this game should look like those?
5. What's the best argument against it, and what would change my mind?
6. Am I sized by my rule, and did I log it?

Passing is a valid outcome. So is a lean that isn't strong enough to bet.
