# KBA 02 — Form, Recency, and Stabilization

**Use this file for:** deciding how much weight recent performance deserves, choosing a lookback
window, and telling the difference between a hot streak (noise) and a real change in ability
(signal). This is where most recreational analysis goes wrong.

---

## 1. The core problem

Observed performance = true ability + noise. Over short windows the noise term dominates, often
overwhelmingly. "He's averaged 31 points over his last four games" is mostly a statement about
variance, not about the player.

The correct mental model is **regression to the mean**: a player's next-game expectation is not
his recent average; it is a weighted blend of his recent average and his longer-term baseline,
where the weight on recent data depends on how many observations you have relative to how noisy
the statistic is.

```
estimate = (observed_rate * n + prior_rate * k) / (n + k)
```

where `k` is the stabilization constant for that statistic (below). When `n = k`, you weight
recent data and the prior equally. This single formula prevents most recency errors.

---

## 2. Stabilization points

These are the sample sizes at which a statistic carries roughly as much signal as noise. Below
this, lean heavily on the prior. Well-studied in baseball, less formally in other sports.

**MLB hitters, in plate appearances `[firm]` (Carleton's stabilization research):**

| Stat | Stabilizes around |
|---|---|
| Strikeout rate (K%) | ~60 PA |
| Walk rate (BB%) | ~120 PA |
| ISO (power) | ~160 PA |
| Home run rate | ~170 PA |
| SLG | ~320 PA |
| OBP | ~460 PA |
| BABIP | ~800+ PA |
| Batting average | ~910 PA |

**MLB pitchers, in batters faced `[firm]`:**

| Stat | Stabilizes around |
|---|---|
| Strikeout rate | ~70 BF |
| Ground ball / fly ball rate | ~70 BF |
| Walk rate | ~170 BF |
| HR rate | ~1,300 BF |
| ERA | effectively never within a season |
| BABIP against | ~2,000 BF |

**Practical consequence:** a pitcher's ERA over five starts is nearly meaningless. His K% over
those same starts is already informative. Use FIP, xFIP, or SIERA rather than ERA for anything
under a full season, and use K% and BB% directly when the sample is small.

**NBA `[approx]`:**

| Stat | Notes |
|---|---|
| Usage rate | Stabilizes fast, ~10–15 games; role is a decision, not a random variable |
| Minutes | Fast, but check for rotation changes and load management |
| Free throw % | ~50–75 attempts |
| 3-point % | Very slow; ~750 attempts for a reliable individual read (over a season, most players' 3P% is mostly noise) |
| Team off/def rating | ~20–25 games for a stable read |

The 3-point number matters enormously for props. A player "shooting 44% from three over his last
10 games" tells you almost nothing about his next game; his career and season rates tell you far
more.

**NFL `[approx]`:** the season is 17 games, so almost nothing stabilizes within it. Offensive
EPA/play carries signal earlier than defensive EPA/play. Pass rate over expectation stabilizes
quickly because it is a coaching decision. Turnover margin and fumble recovery rate are close to
random and regress hard. Multi-year priors and preseason projections deserve more weight in the
first half of the season than most bettors give them.

**NHL `[approx]`:** shooting percentage and save percentage are extremely noisy. PDO (team
shooting % + save %) regresses toward 100 hard; a team running at 103 is getting lucky and its
results will decline regardless of narrative. Expected goals share needs ~25 games.

**Soccer `[approx]`:** xG stabilizes far faster than goals. A team underperforming its xG over
10 matches is usually unlucky, not "wasteful," and this is one of the few genuinely exploitable
recreational insights, though the market prices it too.

---

## 3. Choosing a lookback window

Do not use a single "last 5 games" average. Use a weighted blend:

- **Exponential decay** is the practical default. Weight game *i* games ago by `λ^i`, with λ
  around 0.90–0.95 for high-frequency sports (NBA, MLB, NHL) and 0.80–0.85 for NFL where each
  game carries more information.
- **Always keep a long-term anchor.** A common workable split: 60–70% season-to-date or trailing
  full season, 30–40% recent form. Never 100% recent.
- **Opponent-adjust before you compare.** A player's last five games against bottom-five defenses
  is not the same as five games against top-five defenses. Raw splits are contaminated by
  schedule, and this contamination is the single most common flaw in "recent form" arguments.

---

## 4. Distinguishing noise from a real regime change

This is the actual skill. Recent performance matters *when the underlying situation changed*.
Look for a mechanism, not a trend line.

**Real changes (weight recent data heavily, discard old data):**

| Change | Sport | Effect |
|---|---|---|
| Role or usage change (starter promotion, trade, teammate injury) | All | Immediate and large |
| Return from significant injury | All | Often a genuine reduction in ability for weeks |
| Coaching or coordinator change | NFL, NBA, soccer | Scheme and pace shift |
| Pitch mix change, new pitch added | MLB | Verifiable in pitch-tracking data |
| Line/pairing changes, goalie change | NHL | Large for team and prop projections |
| Rotation or minutes-restriction change | NBA | Directly changes prop baselines |
| Position/alignment change (WR moves to slot) | NFL | Changes target profile |

**Not real changes (ignore the trend):**

- "Hot shooting" over any short window, in any sport
- Scoring streaks unaccompanied by usage or minutes changes
- Team win streaks driven by unsustainable percentages (high PDO, high red-zone TD rate, high
  BABIP, high xG overperformance)
- Anything described as "momentum," "confidence," or "figuring it out"
- Revenge-game and prime-time narratives

The test: **can I name the mechanism?** If the only answer is "he's been playing well," it is
noise and the market has already priced whatever is real.

---

## 5. The hot hand, honestly

The original "hot hand fallacy" research has been partially revised; there is a small measurable
hot-hand effect in some settings once the statistical correction is applied. But the effect size
is tiny relative to both the noise and the bookmaker's hold, and books adjust prop lines upward
after strong games, which usually more than erases it. Treat streaks as priced-in at best.

The exploitable version of "form" is almost always a **role change** that the market has not fully
absorbed, most commonly in the first one or two games after a teammate's injury, before the
sample is large enough for the line to move.

---

## 6. Checklist for any form-based claim

1. What is the sample size, and how does it compare to that statistic's stabilization point?
2. What is the long-term baseline, and what is the blended estimate?
3. Was the schedule during that window unusually easy or hard?
4. Is there a named mechanism for the change, or only a trend?
5. Has the line already moved to reflect it? (If it has, the insight is spent.)
