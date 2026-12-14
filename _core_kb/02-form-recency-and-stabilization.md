# KBA 02 — Form, Recency, and Situational Splits

**Use this file for:** reading recent form and situational splits against the current line:
which windows to show, how to weigh them, when a split deserves trust, and how to tell a real role
change from a hot streak. Effective 2026-12-14 this is the core evidence file for every prop and
form-based read (KBA 11 §2, KBA 09 §2).

---

## 1. The question

Not "what is his average?" but **"how has he done against this line, recently and in games like
this one, and should this game look like those?"** Every window is compared with the line:
average, median, range, and over / push / under counts, with the number of games beside it.

The tools compute these tables from game logs. One builder per sport writes the same tagged
format; one shared tool, `shared/prop_research.py`, turns either into performance-vs-line tables
(reference: `shared/PROP-RESEARCH.md`):
- NFL: `nfl_game_logs.py` (logs tagged with opponent, venue, prime time, division, spread, QB,
  rest, weather).
- NBA: `nba_game_logs.py` (logs tagged with opponent, venue, rest and back-to-back, national TV,
  with/without a teammate, custom date groups). See `NBA-OPERATING-GUIDE.md` §3.

---

## 2. The standard windows

| Window | What it tells you | Watch for |
|---|---|---|
| Last 5 appearances | Current form and current role | Very noisy; one big game moves the average a lot |
| Last 10 appearances | Form with a little more stability | May span seasons or a role change; label them |
| Season | The broad baseline this year | Early-season samples are tiny; old role games inside it |
| Current role | Games in the same usage regime (same QB, same starting role, same minutes band) | Define the role explicitly; show the broader sample too |
| Last season | Useful early in a season or after a quiet start | Roster, coach and role changes since |

**Average vs median.** The median resists one blow-up game; the average shows the upside. When
they diverge (a 120-yard outlier among 40s), say so: an over at 55.5 may clear the average but
not the median, and the median is usually the better guide to a typical game.

**Over counts at the exact line.** "Cleared 58.5 in 7 of 10" is the clearest single summary.
Whole-number lines can push; show pushes separately.

**Volume first.** Show the opportunity behind the production: targets, routes, snaps, carries,
pass attempts, minutes, usage. Production on stable volume repeats better than production built on
efficiency spikes or a couple of long plays.

---

## 3. Situational splits

Build every split the data supports and that fits this game. Each gets games, average, median and
over/under against the line, with seasons and roles labeled.

| Split | Why it can matter | Why it can mislead |
|---|---|---|
| vs this opponent | Same defensive scheme, same coordinator, same personnel matchups (a slot WR vs a team that can't cover the slot) | Two to four games, often across seasons; coordinators and rosters change. Check who is still there |
| Prime time / national TV | Standalone games, short-week scheduling, some teams script differently | Usually a small sample; prime time also means short rest and strong opponents |
| Home vs away | Crowd noise, travel, dome vs outdoors, NBA home whistle and rotations | Often a small real effect; check the opponents in each bucket |
| Division games | Familiar opponents, defenses that have seen the scheme twice a year | Overlaps heavily with "vs this opponent" |
| Rest | NFL short week / extra rest; NBA back-to-back vs rested | Back-to-backs also trigger rest days and minutes limits; check minutes |
| Expected script (spread band, total) | Favorites run late, underdogs throw; high totals mean more plays | Use the pregame spread for expected script, the final margin to see what actually happened |
| Same QB / with or without a teammate | Usage redistribution is the most repeatable situational effect | Absence samples are small; the replacement's role matters |
| vs similar defenses | Groups opponents by a named trait (top-10 run defense, switch-heavy, high blitz rate) | Define the group from a sourced ranking, before looking at the results |

**When a split deserves weight.** A split counts for more when:
1. It agrees with the recent and current-role windows (then it is supporting evidence).
2. There is a mechanism for it to repeat: the same coordinator or scheme, the same on-field
   matchup, the same script pattern, the same teammate absence.
3. It isn't driven by one game (compare its median to its average).
4. It isn't contaminated: garbage time, an injury exit, a different quarterback, a run of weak
   opponents.

A split that **contradicts** the recent windows is worth explaining, not ignoring: was it a
different role, a different QB, a different coordinator? If there is no explanation, it lowers
confidence rather than flipping the call.

**Sample sizes are never hidden.** "3 of 3 vs Dallas" is three games. Show it, weigh it as three
games, and never present it as a guarantee.

---

## 4. Real role changes vs hot streaks

Recent performance deserves the most weight **when the underlying situation changed**. Look for a
mechanism, not a trend line.

**Real changes (weight post-change games heavily; show the older sample too):**

| Change | Sport | Effect |
|---|---|---|
| Role or usage change (starter promotion, trade, teammate injury) | All | Immediate and large |
| Return from significant injury | All | Often a genuine reduction for weeks |
| Coaching or coordinator change | NFL, NBA, soccer | Scheme and pace shift |
| Quarterback change | NFL | Target distribution and volume shift for every receiver |
| Pitch mix change, new pitch added | MLB | Verifiable in pitch-tracking data |
| Line/pairing changes, goalie change | NHL | Large for team and prop reads |
| Rotation or minutes-restriction change | NBA | Directly changes prop baselines |
| Position/alignment change (WR moves to slot) | NFL | Changes target profile |

**Streaks without a mechanism (lower weight):**

- Hot shooting over a short window, in any sport
- Scoring streaks without a usage or minutes change
- Touchdown runs (TDs are the noisiest football stat)
- Team win streaks driven by unsustainable percentages (high PDO, red-zone TD rate, BABIP)

The test: **can I name the mechanism?** If the only answer is "he's been playing well", the
streak still counts as evidence in the recent windows, but it gets less weight than a role change
and the counterargument should say so. Books also raise lines after strong games, so check whether
the line has already moved.

---

## 5. Small samples and the long-run baseline

Short windows are noisy. That is a reason to show several windows side by side, not a reason to
ignore recent form. When windows disagree:

- Ask whether the role changed (section 4). If it did, the post-change games lead.
- If nothing changed, the longer windows (last 10, season, last season) temper the short ones.
- A blend is available when a single number helps:
  `estimate = (recent_rate × n + baseline_rate × k) / (n + k)`, where `k` is roughly the
  stabilization point for that stat (section 6). It is a reference point, not a required step.

The exploitable version of form is usually a **role change the line hasn't fully absorbed**:
the first games after a teammate's injury or a promotion, before the line catches up.

---

## 6. Stabilization reference

Roughly how many observations a stat needs before it carries as much signal as noise. Use these
to judge how much a small window can say.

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

**NBA `[approx]`:**

| Stat | Notes |
|---|---|
| Usage rate | Stabilizes fast, ~10–15 games; role is a decision, not a random variable |
| Minutes | Fast, but check for rotation changes and load management |
| Free throw % | ~50–75 attempts |
| 3-point % | Very slow; ~750 attempts for a reliable individual read |
| Team off/def rating | ~20–25 games for a stable read |

A player "shooting 44% from three over his last 10 games" says little about the next game's threes;
his attempts per game say much more.

**NFL `[approx]`:** the season is 17 games, so almost nothing stabilizes within it. Volume stats
(targets, target share, routes, carries, snap share, pass attempts) settle much faster than
efficiency stats (yards per target, yards per carry, TD rate). Pass rate over expectation
stabilizes quickly because it is a coaching decision. Turnovers and fumble recoveries are close to
random.

**NHL `[approx]`:** shooting and save percentage are extremely noisy; shot volume is far more stable.

**Soccer `[approx]`:** xG and shot volume stabilize far faster than goals.

---

## 7. Checklist for any form-based read

1. Did I show last 5, last 10, season and current role against the line, with game counts?
2. Did I build the situational splits that fit this game, each with its sample size?
3. Do the windows agree? If not, which one leads, and why (role change, QB, coordinator)?
4. Is any window driven by one game, garbage time, an injury exit or weak opponents?
5. What volume sits behind the production, and is it stable?
6. Has the line already moved to reflect what I found?
