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

See the [shared dashboard roadmap](DASHBOARD-ROADMAP.md) for both dashboards.
