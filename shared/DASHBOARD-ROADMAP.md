# Dashboard roadmap: Now, Next, Later

Status labels: **Implemented** is on `main`. **In review** is in an open pull request and not on
`main`. **Proposed** is not built. This is the shared roadmap for Picks and Prop Lab.

### Design stance (approaching a design freeze)

- Keep the current visual direction, design language and layout of both dashboards.
- Favor simplicity, readability and ease of interaction. No clutter.
- No new dependencies, services or infrastructure without a reason the daily use has shown.
- Reuse the data and tools that exist (`update_nba_data.py`, the game-log builders,
  `bet_ledger.py`, `ledger_brief.py`, `prop_lab.py`) before writing new ones.
- When every **Now** item is done, the initial design is finished. Use both dashboards regularly
  and let that experience decide which **Next** or **Later** items earn development. Nothing
  below Now is scheduled.
- **Prop Lab is paused at Phase 1.5** (Cam, Dec 18, 2026). The current Lab and its daily NBA slate
  refresh keep running; no new Lab features until Cam resumes it, starting with conditional pair
  relationships.
- Cam chooses what to build from the questions the daily use actually raises. The "Revisit when"
  milestones below are reminders to look at an idea again, not triggers to build it.

### Now: finish the core experience

| Item | Dashboard | Status |
|---|---|---|
| Automatic daily NBA slate generation, run by the existing scheduled data refresh | Prop Lab | Implemented (PR 24: `--slate`, rebuilt by the K7-grading run of `shared/daily.py`) |
| One permanent, bookmarked Prop Lab page that the daily slate overwrites | Prop Lab | Implemented (PR 24) |
| Simple matchup selector: both teams' full rosters, grouped by team, rotation players first | Prop Lab | Implemented (PR 24: slate matchup menu, player pool, team-grouped menus) |
| Add and remove legs | Prop Lab | Implemented (PR 24) |
| Resolve outstanding bugs, usability issues and data accuracy concerns | Both | Ongoing; no tracked list yet |
| Finalize responsive layouts and visual consistency across both dashboards | Both | Implemented for Prop Lab (PR 27); the four-page Picks redesign is implemented (PR 31). Both adapt from phone to desktop width and to light and dark |

The daily slate keeps two seasons of logs (about 4.3 MB for the 12-game Dec 18, 2026 slate, per
PR 24).

### Next: improve research and performance tracking

| Item | Dashboard | Question it answers | Revisit when | Status |
|---|---|---|---|---|
| Conditional pair relationships. For an anchor leg and a second leg: the second leg's k of n over all shared games, in the games where the anchor cleared, and in the games where it missed. Each group shows its own count and is flagged on its own when small (under 5): a pair can share plenty of games but only two where the anchor missed. Counts only, never multiplied | Prop Lab | When my anchor clears or misses, does the second leg go with it? | Prop Lab resumes | Proposed; first when Prop Lab resumes. The pair shared-game history from PR 24 is its starting point |
| Situational filters: home or road, rest, a minutes threshold, with or without a teammate | Prop Lab | Does this leg's count hold in games like tonight's? | Pick reasoning keeps citing a split the Lab cannot show | Proposed |
| Claude vs. GPT agreement and disagreement | Picks | How do picks do when the agents agree or split? | A few dozen selections both agents took | Proposed |
| Why picks missed: did the logged "against" factor happen? | Picks | Are the misses the ones each pick warned about? | About 50 graded picks | Proposed; the factors on each pick are the starting point |
| Forecast accuracy and calibration | Picks | Is a stat's forecast consistently high or low? | 10 or more forecasts of one stat | Proposed; Forecasts already shows MAE, bias and n |
| Historical performance filters and search | Picks | Can I find an old pick or a past spot quickly? | A few hundred bets in the ledger | Proposed |
| NFL as a full part of Prop Lab: a roster capture so `selectors` and the player pool work like NBA, and a scheduled NFL slate page | Prop Lab | Can I research NFL parlays each week like NBA ones? | Cam wants weekly NFL parlay research | Proposed, deferred (the engine and `--slate` already handle NFL logs) |

### Later: optional advanced capabilities

| Item | Dashboard | Status |
|---|---|---|
| Advanced statistical visualizations | Both | Proposed |
| Simulation scores, validated predictive probabilities and correlation modeling | Both | Skipped for now (Cam, Dec 18, 2026): when shared-game history is thin, show how thin it is (each group's n), not a modeled percentage |
| Sportsbook line and injury data integrations (free sources only) | Both | Proposed |
| Private remote access and additional automation (the published Picks page embeds every pick with its reasoning; decide who may open it before changing where it goes) | Both | Proposed |
| Performance optimizations as the datasets grow | Both | Proposed |

### Standing constraints

- Prop Lab stays local and separate from the ledger: it never reads or writes the picks ledger.
- Prop Lab shows counts ("k of n"), never chances; hit rates are not multiplied together and
  nothing is priced. Roadmap items keep to this unless a price-math request says otherwise.
- Only free sources: no paid APIs or subscriptions.
- A tool built for one sport needs a counterpart for the other, or lives in `shared/`.
- Output with private picks is never committed to this public repository.
