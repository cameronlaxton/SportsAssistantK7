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

- **Picks scorecard header:** generated time, the cutoff and the open-picks line, with KPI tiles
  and an agent filter (Claude, GPT or both).
- **Performance:** cumulative hit rate, daily record, hit rate by market, and projection vs result.
- **Latest results:** the newest graded picks.
- **Projection accuracy:** numeric projections against actuals, by stat.
- **Picks by day:** a compact day strip above one table, grouped by game: pick (stance, conditional
  and watchlist tags), line, projection, actual, a small bar for the projection past the line with
  the result dot, and the result. Each row opens by default to its reasoning, counterargument and
  what would change the view; a row's chevron and "Hide all reasoning" fold them, and a link from a
  chart or the open-picks line opens the row it lands on. Projections show one decimal on screen.
  The daily chart shows only the latest slates that fit; the table keeps the full history.
- **Factors:** hit rate by the factor kind and direction each pick cited, with sample sizes (a log, not a rate).
- **Charts** are inline SVG with no scripts loaded from elsewhere; only the fonts are fetched, with
  system fonts as the fallback. Layout adapts from phone to desktop width, in light and dark.
- **Chart convention:** cushion is the projection (or the actual) beyond the line on the side
  picked; props and totals as a percent of the line, spreads in points. No prices, edges or
  stake sizes.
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
