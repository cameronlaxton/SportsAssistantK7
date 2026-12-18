# Picks dashboard: what it shows and where it is going

The Picks dashboard is the readable view of the private picks ledger: a scorecard of how each
agent's calls did against the line, the projections behind them and the reasoning each pick
carried. It reads the ledger and changes nothing in it. Prop Lab, the companion page for
several-leg research, is documented in `shared/PROP-LAB.md`.

How it is produced, scheduled and published lives in `shared/DAILY.md` ("Readable views" and
"Run records"). This file covers what the page is and what may be added.

| Piece | File |
|---|---|
| Generator (`brief`, `recap` and `dashboard` views) | `shared/ledger_brief.py` |
| Page (filled with two JSON blocks, `dash-data` and `dash-meta`) | `shared/dashboard_template.html`; ship the two together |

## Implemented

Four pages share one set of filters (last 7, 14 or 30 days or all dates; sport; Claude, GPT or both).
Only Claude and GPT appear: an entry with no author is listed in a data-issue banner by id until it is
credited (`bet_ledger.py attribute`), never drawn under a third category.

- **Overview:** win rate with the decided count, won, lost and pending (pushes and voids beside them),
  a daily wins-up, losses-down chart whose days open that slate in Picks by day or in the Ledger,
  record by agent, recent form (last 7 days against the 7 before, when the ledger covers them) and
  hit rate by market with W-L, n and pending.
- **Picks by day:** one slate at a time. Each pick folds to its name, side and market, its agent and
  result, and keeps any "Only if" condition visible. Opened, it shows the line, forecast and actual
  (final score for game bets, legs for parlays); for a prop, the player's last 5, last 10 and
  home-or-road games this season with n and the last five games as bars against the line, counting
  only games finished before the pick was logged (from `--history`; otherwise "Recent history
  unavailable" with the reason). Then the pick's Why, What could go against it and What would change
  the pick, verbatim with their paragraphs; **Factors and sources** (each logged factor with its
  direction, weight and n, and each cited source with its time); and the record (projection method,
  stance, logged time, reviews, grade source).
- **Ledger:** slate date, bet (name and side), matchup, agent and result, ten to a page, with a result
  filter. No lines, prices, ROI or EV.
- **Forecasts:** forecast against actual by stat with MAE, bias (actual minus forecast) and n; each
  row opens its exact pick in Picks by day. Actual zeros are kept.
- **Charts** are inline SVG with no scripts loaded from elsewhere; only the fonts are fetched. Layout
  adapts from 320 px phones to desktop, in light and dark.
- **Morning recap and evening brief** use the same generator and the same ledger.

## Roadmap: Now, Next, Later

Status labels: **Implemented** is on `main`. **In review** is in an open pull request and not on
`main`. **Proposed** is not built. This block is the same in `shared/DASHBOARD.md` and
`shared/PROP-LAB.md`; change both together.

### Design stance (approaching a design freeze)

- Keep the current visual direction, design language and layout of both dashboards.
- Favor simplicity, readability and ease of interaction. No clutter.
- No new dependencies, services or infrastructure without a reason the daily use has shown.
- Reuse the data and tools that exist (`update_nba_data.py`, the game-log builders,
  `bet_ledger.py`, `ledger_brief.py`, `prop_lab.py`) before writing new ones.
- When every **Now** item is done, the initial design is finished. Use both dashboards regularly
  and let that experience decide which **Next** or **Later** items earn development. Nothing
  below Now is scheduled.

### Now: finish the core experience

| Item | Dashboard | Status |
|---|---|---|
| Automatic daily NBA slate generation, run by the existing scheduled data refresh | Prop Lab | Implemented (PR 24: `--slate`, rebuilt by the K7-grading run of `shared/daily.py`) |
| One permanent, bookmarked Prop Lab page that the daily slate overwrites | Prop Lab | Implemented (PR 24) |
| Simple matchup selector: both teams' full rosters, grouped by team, rotation players first | Prop Lab | Implemented (PR 24: slate matchup menu, player pool, team-grouped menus) |
| Add and remove legs | Prop Lab | Implemented (PR 24) |
| Resolve outstanding bugs, usability issues and data accuracy concerns | Both | Ongoing; no tracked list yet |
| Finalize responsive layouts and visual consistency across both dashboards | Both | In review (Picks by day as a table, Prop Lab header tidy and link to the Picks page); both already adapt from phone to desktop width and to light and dark |

The daily slate keeps two seasons of logs (about 4.3 MB for the 12-game Dec 18, 2026 slate, per
PR 24).

### Next: improve research and performance tracking

| Item | Dashboard | Status |
|---|---|---|
| Conditional relationships and pair performance (how a leg does when another leg clears or misses) | Prop Lab | Proposed; the pair shared-game history added in PR 24 is its starting point |
| Situational filters, minutes thresholds and teammate availability | Prop Lab | Proposed |
| Claude vs. GPT agreement and disagreement analysis | Picks | Proposed |
| Historical performance filters and search | Picks | Proposed |
| Structured analysis of why picks missed (reason tags and the counterargument each pick carried) | Picks | Proposed; the hit rate by factor kind is the starting point |
| Projection accuracy and calibration improvements | Picks | Proposed |
| NFL as a full part of Prop Lab: a roster capture so `selectors` and the player pool work like NBA, and a scheduled NFL slate page | Prop Lab | Proposed, deferred (Cam: it can wait; the engine and `--slate` already handle NFL logs, but NFL has no roster capture and no NFL page is scheduled) |

### Later: optional advanced capabilities

| Item | Dashboard | Status |
|---|---|---|
| Advanced statistical visualizations | Both | Proposed |
| Validated predictive probabilities and correlation modeling (same-game legs need a copula, and a parlay is graded apart from its legs) | Both | Proposed |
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
