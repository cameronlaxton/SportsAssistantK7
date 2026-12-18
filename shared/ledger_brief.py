"""Readable views of the private suggestion ledger: evening brief, morning recap, dashboard.

    python ledger_brief.py --ledger L brief     [--date D] --out DIR   brief.md + brief-chart.svg
    python ledger_brief.py --ledger L recap     [--date D] --out DIR   recap.md (+ misses.json)
    python ledger_brief.py --ledger L dashboard              --out DIR   dashboard.html

The dashboard page is dashboard_template.html beside this file; ship the two together.

Read-only: never writes the ledger. Output holds private ledger contents, so write it outside
this public repository (a temp folder) and never commit it here.

Every number comes from the ledger. "Cushion" is how far a number sits from the line on the side
picked: positive means it clears the line in the pick's favour. For a spread the projection is read
as the picked team's margin (cushion = margin + line); for over/under it is the stat or total.
No prices, edges or stake sizes are computed.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bet_ledger as bl  # noqa: E402

ET = ZoneInfo("America/New_York")
AGENTS = ("claude", "gpt")
COLORS = {"claude": "#257de0", "gpt": "#f47230"}   # categorical slots 1 and 2 (validated pair)
NAMES = {"claude": "Claude", "gpt": "GPT", "unattributed": "Untagged"}


def agent_of(e) -> str:
    return e.get("agent") or "unattributed"


def agents(state, day=None):
    """Both agents always; older untagged entries only when present."""
    extra = sorted({agent_of(e) for e in state.values() if day is None or e["slate_date"] == day} - set(AGENTS))
    return [*AGENTS, *extra]


def today_et() -> str:
    return datetime.now(ET).date().isoformat()


def load(path) -> dict:
    return bl.fold(bl.read_events(bl.ledger_path(path)))


def result(e) -> str:
    return "void" if e.get("voided") else (e.get("settlement") or {}).get("result", "open")


def _num(x):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def cushion(e, value):
    """Distance of a value (projection or actual) from the line, positive = favours the pick."""
    sel, market = e["selection"], e["market"]
    line = _num(sel.get("line"))
    if e["kind"] != "single" or line is None:
        return None
    if market == "spread":
        v = _num(value)
        if v is None and isinstance(value, str) and "-" in value:      # actual is "away-home"
            try:
                a, h = (float(p) for p in value.split("-", 1))
            except ValueError:
                return None
            v = (a - h) if sel["team"] == e["game"]["away"] else (h - a)
        return None if v is None else round(v + line, 2)
    v = _num(value)
    if v is None and isinstance(value, str) and "-" in value:
        try:
            a, h = (float(p) for p in value.split("-", 1))
        except ValueError:
            return None
        if market == "total":
            v = a + h
        elif market == "team_total" and sel.get("team") in (e["game"]["away"], e["game"]["home"]):
            v = a if sel["team"] == e["game"]["away"] else h
    if v is None or sel.get("side") not in ("over", "under"):
        return None
    return round((v - line) if sel["side"] == "over" else (line - v), 2)


def game_label(e) -> str:
    g = e["game"]
    t = g.get("tip_et") or g.get("kickoff_et")
    return f"{g['away']}@{g['home']}" + (f" {t} ET" if t else "")


def singles(state, day=None, agent=None):
    return [e for e in state.values() if e["kind"] == "single"
            and (day is None or e["slate_date"] == day) and (agent is None or agent_of(e) == agent)]


def _counts(entries, key):
    c = defaultdict(int)
    for e in entries:
        c[key(e)] += 1
    return ", ".join(f"{k} {v}" for k, v in sorted(c.items()))


def _conditions(e) -> list[str]:
    """Both single strings and lists occur in the ledger."""
    items = e.get("conditions") or []
    return [str(item) for item in items] if isinstance(items, list) else [str(items)]


def _pick_block(e, state) -> list[str]:
    price = e.get("price") or {}
    book = f", {price['book']}" if price.get("book") else ""
    proj = e.get("projection") or {}
    out = [f"**{bl.describe(e, state)}{book}** · {e['sport'].upper()} {game_label(e)} · {e['stance']}"
           f"{' · ' + e['status'] if e.get('status') in ('watchlist', 'conditional') else ''} · `{e['id']}`"]
    if proj:
        c = cushion(e, proj.get("value"))
        out.append(f"- Projection {proj['value']:g} vs line {e['selection'].get('line', 'n/a')}"
                   + (f" (cushion {c:+g})" if c is not None else "") + f"; {proj.get('method', '')}")
    out.append(f"- Why: {e['reason']}")
    out.append(f"- Against: {e['counterargument']}")
    out.append(f"- Would change the view: {e['falsifier']}")
    if conditions := _conditions(e):
        out.append("- Conditions: " + "; ".join(conditions))
    for r in e.get("reviews") or []:
        out.append(f"- Review {r['at'][11:16]} UTC: {r['action']}: {r.get('reason', '')}")
    if e.get("voided"):
        out.append(f"- Voided: {e['voided'].get('reason', '')}")
    return out


def runs_on(runs, day, agent):
    return [r for r in runs or [] if r.get("agent") == agent
            and datetime.fromisoformat(r["at"]).astimezone(ET).date().isoformat() == day]


_DUE_KEYS = re.compile(r"\s*\((?:\d{4}-\d{2}-\d{2}:[A-Z]+@[A-Z]+(?:,\s*)?)+\)\s*$")


def _error_message(text: str) -> str:
    """The human part of a failed-run summary: the embedded CLI "result" (JSON-decoded), else
    "api_error", else the plain text; worker due-game keys and raw JSON fragments are removed."""
    text = _DUE_KEYS.sub("", text or "").strip()
    for key in ("result", "api_error"):
        m = re.search(r'"%s"\s*:\s*"((?:[^"\\]|\\.)*)"' % key, text)
        if m:
            try:
                return json.loads('"' + m.group(1) + '"').strip()
            except ValueError:
                return m.group(1).strip()
    kind, _, rest = text.partition(":")
    t = re.search(r"timed out after ([\d.]+) seconds", rest)
    if t:                                     # subprocess timeouts quote the whole command line
        return f"{kind.strip()}: the model call timed out after {float(t.group(1)):g} s"
    if re.search(r'[{}]|":', rest):          # a cut-off JSON payload with no readable message
        return f"{kind.strip()} (details cut off in the run record)"
    return text if rest.strip() else f"{kind.strip()} (no message)"


def _short_error(text: str) -> str:
    msg = _error_message(text)
    return msg if len(msg) <= 160 else msg[:157] + "..."


def _runs_text(runs) -> str:
    """Runs in time order; consecutive failures with the same full error collapse into one line."""
    return "; ".join(_run_items(runs))


def _run_items(runs) -> list[str]:
    """One readable line per run, or per streak of identical failures."""
    out, i = [], 0
    while i < len(runs):
        r = runs[i]
        if r["status"] != "failed":
            out.append(_run_line(r))
            i += 1
            continue
        msg, j = _error_message(r.get("summary", "")), i
        while (j + 1 < len(runs) and runs[j + 1]["status"] == "failed"
               and _error_message(runs[j + 1].get("summary", "")) == msg):
            j += 1
        first, last = (datetime.fromisoformat(x["at"]).astimezone(ET).strftime("%I:%M %p").lstrip("0") for x in (r, runs[j]))
        shown = msg if len(msg) <= 160 else msg[:157] + "..."
        out.append(f"{j - i + 1} failed runs {first} to {last} ET: {shown}" if i != j
                   else f"{first} ET {(r.get('sport') or '').upper()} failed: {shown}".replace("  ", " "))
        i = j + 1
    return out


def _run_line(r) -> str:
    t = datetime.fromisoformat(r["at"]).astimezone(ET).strftime("%I:%M %p").lstrip("0")
    what = " ".join(x for x in ((r.get("sport") or "").upper(), r.get("stage") or "") if x)
    body = f"{t} ET {what} {r['status']}".replace("  ", " ")
    if r["status"] != "failed":
        body += f", {r.get('added', 0)} added" + (f", {r['reviewed']} reviews" if r.get("reviewed") else "")
    summary = _short_error(r["summary"]) if r["status"] == "failed" else r.get("summary")
    return body + (f" ({summary})" if summary else "") + f" [{r.get('source', '')}]"


def no_picks_text(name, day, runs) -> str:
    if runs is None:      # ledger predates run records
        return (f"No {name} picks are logged for {day}. The ledger cannot tell whether the job "
                "did not run (PC asleep or offline, schedule outage) or ran and found nothing worth a call.")
    if not runs:
        return (f"No {name} picks are logged for {day}, and no {name} picks run was recorded: the job did not run "
                "(PC asleep or offline, task disabled, or picks not requested).")
    failed = sum(r["status"] == "failed" for r in runs)
    return (f"No {name} picks are logged for {day}. {len(runs)} run(s) recorded" + (f", {failed} failed" if failed else "")
            + ": " + _runs_text(runs))


def brief(state, day, runs=None) -> str:
    lines = [f"# Picks brief: {day}", ""]
    rel = {}
    for p in bl.comparisons({k: v for k, v in state.items() if v["slate_date"] == day}):
        rel[p["claude"]] = rel[p["gpt"]] = p["relation"]
    rows = ["| Agent | Picks | By sport | By stance |", "|---|---|---|---|"]
    for a in agents(state, day):
        es = singles(state, day, a)
        rows.append(f"| {NAMES[a]} | {len(es)} | {_counts(es, lambda e: e['sport'].upper()) or '-'} | "
                    f"{_counts(es, lambda e: e['stance']) or '-'} |")
    lines += rows + [""]
    for a in agents(state, day):
        es = sorted(singles(state, day, a), key=lambda e: (e["sport"], game_label(e), e["market"]))
        lines += [f"## {NAMES[a]}", ""]
        today_runs = None if runs is None else runs_on(runs, day, a)
        if not es:
            lines += [no_picks_text(NAMES[a], day, today_runs), ""]
            continue
        if today_runs:
            lines += ["Runs: " + _runs_text(today_runs), ""]
        for e in es:
            block = _pick_block(e, state)
            if e["id"] in rel:
                block[0] += f" · {rel[e['id']]} with the other agent"
            lines += block + [""]
        parlays = [e for e in state.values() if e["kind"] == "parlay" and e["slate_date"] == day and agent_of(e) == a]
        for p in parlays:
            lines += [f"**{bl.describe(p, state)}** · `{p['id']}`", f"- Why: {p['reason']}",
                      f"- Against: {p['counterargument']}", ""]
    lines.append("Cushion = projection minus line on the side picked. Historical counts describe the past; "
                 "they are not probabilities.")
    return "\n".join(lines) + "\n"


def recap(state, day) -> tuple[str, list[dict]]:
    lines, misses = [f"# Results recap: {day} slate", ""], []
    rows = ["| Agent | W-L-P | Void | Still open |", "|---|---|---|---|"]
    for a in agents(state, day):
        es = singles(state, day, a)
        r = defaultdict(int)
        for e in es:
            r[result(e)] += 1
        rows.append(f"| {NAMES[a]} | {r['win']}-{r['loss']}-{r['push']} | {r['void']} | {r['open']} |")
    lines += rows + [""]
    for a in agents(state, day):
        es = singles(state, day, a)
        lines += [f"## {NAMES[a]}", ""]
        if not es:
            lines += [f"No {NAMES[a]} picks were logged for {day}.", ""]
            continue
        lines += ["| Result | Pick | Line | Projection | Actual | Actual cushion | Id |", "|---|---|---|---|---|---|---|"]
        for e in sorted(es, key=lambda e: (result(e) != "loss", e["sport"], game_label(e))):
            s = e.get("settlement") or {}
            proj = (e.get("projection") or {}).get("value")
            c = cushion(e, s.get("actual"))
            lines.append(f"| {result(e)} | {bl.describe(e, state)} ({game_label(e)}) | {e['selection'].get('line', '')} | "
                         f"{'' if proj is None else proj} | {'' if s.get('actual') is None else s['actual']} | "
                         f"{'' if c is None else f'{c:+g}'} | `{e['id']}` |")
            if result(e) == "loss":
                misses.append(dict(id=e["id"], agent=a, pick=bl.describe(e, state), game=game_label(e),
                                   sport=e["sport"], line=e["selection"].get("line"), projection=proj,
                                   actual=s.get("actual"), actual_cushion=c, reason=e["reason"],
                                   counterargument=e["counterargument"], falsifier=e["falsifier"],
                                   factors=e.get("factors"), reviews=e.get("reviews"),
                                   source=s.get("source")))
        lines.append("")
    open_ = [e for e in singles(state, day) if result(e) == "open"]
    if open_:
        lines += ["Still open (grading retries at 11:45 AM and 2:45 PM ET): "
                  + ", ".join(f"`{e['id']}`" for e in open_), ""]
    return "\n".join(lines) + "\n", misses


# ---------------------------------------------------------------- charts (plain SVG, no dependencies)

def _scaled(e, c):
    """Cushion in comparable units: % of the line for over/under markets, points for spreads."""
    if c is None:
        return None
    if e["market"] == "spread":
        return c
    line = abs(e["selection"].get("line") or 0)
    return round(100 * c / line, 1) if line else None


def cushion_svg(state, entries, title) -> str:
    """Bars: projection cushion per pick; dot = actual cushion once graded. Props and totals are
    scaled to % of the line so a 6.5-rebound prop and a 216.5-yard prop share one axis; spreads
    get their own panel in points."""
    panels = {"pct": [], "pts": []}
    for e in entries:
        pc = cushion(e, (e.get("projection") or {}).get("value"))
        ac = cushion(e, (e.get("settlement") or {}).get("actual"))
        ps, as_ = _scaled(e, pc), _scaled(e, ac)
        if ps is not None or as_ is not None:
            panels["pts" if e["market"] == "spread" else "pct"].append((e, pc, ac, ps, as_))
    if not any(panels.values()):
        return ""
    lw, pw, rh, gap = 400, 340, 24, 56
    w = lw + pw + 190
    h = 46 + sum(gap + rh * len(r) for r in panels.values() if r)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           'font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="12" role="img">',
           f'<title>{html.escape(title)}</title><rect width="{w}" height="{h}" fill="#ffffff"/>',
           f'<text x="12" y="20" font-size="14" font-weight="600" fill="#191919">{html.escape(title)}</text>',
           '<text x="12" y="36" fill="#666666">Bar: projection beyond the line on the side picked '
           '(right = clears it). Dot: actual, once graded.</text>']
    y = 46
    x0 = lw + pw / 2
    for kind, rows in panels.items():
        if not rows:
            continue
        unit = "%" if kind == "pct" else " pts"
        vals = [abs(v) for r in rows for v in (r[3], r[4]) if v is not None] or [1]
        span = max(max(vals), 1) * 1.1
        sx = lambda v: x0 + v / span * (pw / 2)  # noqa: E731
        head = "Props and totals: % of the line" if kind == "pct" else "Spreads: points vs the line"
        out.append(f'<text x="12" y="{y + 16}" font-weight="600" fill="#191919">{head}</text>')
        top = y + 24
        bottom = top + rh * len(rows)
        out.append(f'<line x1="{x0}" y1="{top}" x2="{x0}" y2="{bottom}" stroke="#999999" stroke-width="1"/>')
        for i, (e, pc, ac, ps, as_) in enumerate(rows):
            ry = top + i * rh
            color = COLORS.get(agent_of(e), "#888888")
            label = f"{NAMES.get(agent_of(e), '?')}: {bl.describe(e)}"
            label = html.escape(label if len(label) <= 58 else label[:57] + "…")
            out.append(f'<text x="{lw - 8}" y="{ry + 16}" text-anchor="end" fill="#191919">{label}</text>')
            tip = [bl.describe(e), f"line {e['selection'].get('line')}"]
            if ps is not None:
                a_, b_ = sorted((sx(0), sx(ps)))
                out.append(f'<rect x="{a_:.1f}" y="{ry + 5}" width="{max(b_ - a_, 2):.1f}" height="{rh - 10}" rx="4" fill="{color}"/>')
                tip.append(f"projection {e['projection']['value']} ({pc:+g})")
            if as_ is not None:
                out.append(f'<circle cx="{sx(as_):.1f}" cy="{ry + rh / 2}" r="5" fill="#191919" stroke="#ffffff" stroke-width="2"/>')
                tip.append(f"actual {(e.get('settlement') or {}).get('actual')} ({result(e)})")
            proj = (e.get("projection") or {}).get("value")
            val = " · ".join(x for x in (
                f"proj {proj:g} vs {e['selection'].get('line'):g}" if ps is not None else "",
                f"actual {ac:+g} {result(e)}" if as_ is not None else "") if x)
            out.append(f'<text x="{lw + pw + 8}" y="{ry + 16}" fill="#666666">{html.escape(val)}</text>')
            out.append(f'<rect x="0" y="{ry}" width="{w}" height="{rh}" fill="transparent"><title>'
                       f'{html.escape("; ".join(tip))}</title></rect>')
        lim = span / 1.1
        for v in (-lim, 0, lim):
            out.append(f'<text x="{sx(v):.1f}" y="{bottom + 16}" text-anchor="middle" fill="#666666">{v:+.1f}{unit}</text>')
        y = bottom + 32
    out.append("</svg>")
    return "\n".join(out)


def hit_series(state):
    """Cumulative wins/losses by agent per slate date."""
    days = sorted({e["slate_date"] for e in singles(state)})
    series = {a: [] for a in agents(state)}
    for a in series:
        w = lo = 0
        for d in days:
            for e in singles(state, d, a):
                w += result(e) == "win"
                lo += result(e) == "loss"
            series[a].append(dict(day=d, win=w, loss=lo, rate=round(w / (w + lo), 3) if w + lo else None))
    return days, series


def factor_table(state):
    """Hit rate by factor kind and direction, per agent (decided singles only)."""
    rows = defaultdict(lambda: dict(win=0, loss=0))
    for e in singles(state):
        r = result(e)
        if r not in ("win", "loss"):
            continue
        seen = set()
        for f in e.get("factors") or []:
            for key in ((agent_of(e), f["kind"], f["points"]), ("all", f["kind"], f["points"])):
                if key not in seen:
                    seen.add(key)
                    rows[key][r] += 1
    if len({k[0] for k in rows} - {"all"}) < 2:            # "all" would only repeat one agent
        rows = {k: v for k, v in rows.items() if k[0] != "all"}
    return [dict(agent=k[0], kind=k[1], points=k[2], win=v["win"], loss=v["loss"],
                 rate=round(v["win"] / (v["win"] + v["loss"]), 3)) for k, v in sorted(rows.items())]


STAT_NAMES = {"ra": "rebounds + assists", "pra": "points + rebounds + assists", "pr": "points + rebounds",
              "pa": "points + assists", "threes": "3-pointers made"}


def _pick_name(e) -> str:
    """bet_ledger.describe with readable stat names (passing_yards -> passing yards, ra -> rebounds + assists)."""
    if e["market"] != "player_prop":
        return bl.describe(e)
    sel = e["selection"]
    stat = STAT_NAMES.get(sel["stat"], sel["stat"].replace("_", " "))
    odds = (e.get("price") or {}).get("odds")
    return f"{sel['player']} {sel['side']} {sel['line']} {stat}" + (f" ({odds:+d})" if isinstance(odds, int) else "")


def _market_label(e) -> str:
    if e["market"] == "player_prop":
        return f"{e['sport'].upper()} props"
    return f"{e['sport'].upper()} {e['market'].replace('_', ' ')}"


def _pick_data(e, state, runs=None) -> dict:
    s = e.get("settlement") or {}
    proj = e.get("projection") or {}
    pc, ac = cushion(e, proj.get("value")), cushion(e, s.get("actual"))
    price = e.get("price") or {}
    return dict(
        id=e["id"], agent=agent_of(e), day=e["slate_date"], sport=e["sport"].upper(), market=_market_label(e),
        pick=_pick_name(e), game=game_label(e), book=price.get("book"), stance=e.get("stance"),
        status=e.get("status"), conditions=_conditions(e), line=e["selection"].get("line"),
        projection=proj.get("value"), method=proj.get("method"), proj_pct=_scaled(e, pc), actual_pct=_scaled(e, ac),
        unit="pts" if e["market"] == "spread" else "%", actual=s.get("actual"), result=result(e),
        reason=e.get("reason"), against=e.get("counterargument"), falsifier=e.get("falsifier"),
        reviews=[dict(at=r["at"][:16].replace("T", " "), action=r["action"], reason=r.get("reason"))
                 for r in e.get("reviews") or []])


def _result_time(e) -> datetime:
    """Order grades by instant. Older records and manual voids may only have a slate date."""
    stamp = (e.get("settlement") or {}).get("graded_at")
    if stamp:
        try:
            dt = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
            if dt.tzinfo is not None:
                return dt.astimezone(timezone.utc)
        except ValueError:
            pass
    return datetime.fromisoformat(e["slate_date"]).replace(tzinfo=ET)


def _slate_day(e):
    """slate_date as a calendar date (hyphenated or compact); None when it does not parse."""
    try:
        return date.fromisoformat(str(e["slate_date"]))
    except (KeyError, ValueError):
        return None


def dashboard_data(state, runs=None) -> dict:
    """Everything the dashboard draws, as plain JSON. Every value comes from the ledger or run records."""
    now = datetime.now(ET)                                   # one instant: window bounds and "generated" agree
    today = now.date()
    all_agents = agents(state)
    days = sorted({e["slate_date"] for e in state.values()}, reverse=True)
    singles_all = singles(state)
    totals = {}
    week_start = today - timedelta(days=6)                    # Last 7: seven calendar days ET through today
    for a in all_agents:
        es = singles(state, agent=a)
        r = defaultdict(int)
        for e in es:
            r[result(e)] += 1
        recent = [e for e in es if (d := _slate_day(e)) is not None and week_start <= d <= today]
        rw, rl = (sum(result(e) == k for e in recent) for k in ("win", "loss"))
        errs = [abs(e["settlement"]["actual"] - e["projection"]["value"]) for e in es
                if e.get("projection") and isinstance((e.get("settlement") or {}).get("actual"), (int, float))]
        totals[a] = dict(win=r["win"], loss=r["loss"], push=r["push"], void=r["void"], open=r["open"],
                         picks=len(es), last7=dict(win=rw, loss=rl),
                         mae=round(sum(errs) / len(errs), 2) if errs else None, mae_n=len(errs))
    graded_days = sorted({e["slate_date"] for e in singles_all if result(e) in ("win", "loss")})
    daily = {a: [dict(day=d, win=sum(result(e) == "win" for e in singles(state, d, a)),
                      loss=sum(result(e) == "loss" for e in singles(state, d, a))) for d in graded_days]
             for a in all_agents}
    markets = defaultdict(lambda: dict(win=0, loss=0))
    for e in singles_all:
        if result(e) in ("win", "loss"):
            markets[(agent_of(e), _market_label(e))][result(e)] += 1
    factors = [f for f in factor_table(state) if f["agent"] != "all"]
    picks = [_pick_data(e, state) for e in singles_all]
    # Grades are recorded to the second. Break ties by newest entry in ledger creation order.
    graded = sorted((p for p in reversed(picks) if p["result"] in ("win", "loss", "push", "void")),
                    key=lambda p: _result_time(state[p["id"]]), reverse=True)[:25]
    day_runs = {d: {a: (None if runs is None else _run_items(runs_on(runs, d, a)) or None) for a in all_agents}
                for d in days}
    no_picks = {d: {a: no_picks_text(NAMES.get(a, a), d, None if runs is None else runs_on(runs, d, a))
                    for a in all_agents} for d in days}
    return dict(
        generated=now.strftime("%b %d, %Y %I:%M %p ET").replace(" 0", " "),
        agents=[dict(key=a, name=NAMES.get(a, a)) for a in all_agents], totals=totals, graded_days=graded_days,
        daily=daily, markets=[dict(agent=k[0], market=k[1], **v) for k, v in sorted(markets.items())],
        factors=factors, picks=picks, recent=graded, days=days, runs=day_runs, no_picks=no_picks,
        errors=bl.projection_errors(state))


TEMPLATE = Path(__file__).resolve().with_name("dashboard_template.html")
_SLOTS = (("__DASH_META__", "dash-meta"), ("__DASH_DATA__", "dash-data"))


def _embed(obj) -> str:
    """JSON that can sit inside <script type="application/json">: nothing in it can close the tag."""
    return json.dumps(obj, default=str).replace("</", "<\\/")


def build_revision() -> str:
    """Content hash of the generator and its template, so a published page names the code that drew it.

    Line endings are normalised, so a Windows and a Linux checkout of the same commit agree."""
    h = hashlib.sha256()
    for path in (Path(__file__).resolve(), TEMPLATE):
        h.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]


def _latest_et(stamps) -> str | None:
    """Latest of some ISO timestamps, shown in ET. Stamps without a zone, that do not parse or that
    cannot be expressed in ET are skipped; the rest are compared by instant."""
    best = None
    for stamp in stamps:
        try:
            dt = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
            if dt.tzinfo is None:
                continue
            et = dt.astimezone(ET)
        except (ValueError, OverflowError):
            continue
        if best is None or et > best:
            best = et
    return best.strftime("%b %d, %Y %I:%M %p ET").replace(" 0", " ") if best else None


def dashboard_meta(state) -> dict:
    """Build revision and data cutoff, kept apart from the build time in dashboard_data()["generated"]."""
    return dict(revision=build_revision(),
                logged_through=_latest_et(e.get("created_at") for e in state.values() if e.get("created_at")),
                graded_through=_latest_et((e.get("settlement") or {}).get("graded_at") for e in state.values()
                                          if (e.get("settlement") or {}).get("graded_at")))


def render_dashboard(data: dict, meta: dict) -> str:
    """Fill dashboard_template.html (beside this file) with the data. The page loads no scripts from elsewhere."""
    try:
        page = TEMPLATE.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError(
            f"dashboard template missing: {TEMPLATE.name} must ship beside {Path(__file__).name}") from None
    for slot, _ in _SLOTS:
        if page.count(slot) != 1:
            raise ValueError(f"{TEMPLATE.name} must contain {slot} exactly once")
    for slot, block in _SLOTS:
        if f'<script id="{block}" type="application/json">{slot}</script>' not in page:
            raise ValueError(f"{TEMPLATE.name} must hold {slot} in its {block} JSON block")
    # Meta first: it is generated here. Data last, so ledger text is never searched for a slot.
    return page.replace("__DASH_META__", _embed(meta)).replace("__DASH_DATA__", _embed(data))


def dashboard(state, runs=None) -> str:
    return render_dashboard(dashboard_data(state, runs), dashboard_meta(state))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", help="Ledger file (default $BET_LEDGER)")
    ap.add_argument("view", choices=("brief", "recap", "dashboard"))
    ap.add_argument("--date", help="Slate date (default: today ET for brief, yesterday ET for recap)")
    ap.add_argument("--out", required=True, help="Output folder (outside this public repo)")
    args = ap.parse_args(argv)
    state, out = load(args.ledger), Path(args.out)
    rp = bl.runs_path(bl.ledger_path(args.ledger))
    runs = bl.read_runs(bl.ledger_path(args.ledger)) if rp.exists() else None
    out.mkdir(parents=True, exist_ok=True)
    if args.view == "brief":
        day = args.date or today_et()
        (out / "brief.md").write_text(brief(state, day, runs), encoding="utf-8")
        svg = cushion_svg(state, sorted(singles(state, day), key=lambda e: (agent_of(e), e["sport"])),
                          f"{day}: projection vs line, both agents")
        if svg:
            (out / "brief-chart.svg").write_text(svg, encoding="utf-8")
        print(json.dumps({a: len(singles(state, day, a)) for a in agents(state, day)} | {"date": day, "chart": bool(svg)}))
    elif args.view == "recap":
        from datetime import timedelta
        day = args.date or (datetime.now(ET).date() - timedelta(days=1)).isoformat()
        text, misses = recap(state, day)
        (out / "recap.md").write_text(text, encoding="utf-8")
        (out / "misses.json").write_text(json.dumps(misses, indent=1), encoding="utf-8")
        svg = cushion_svg(state, singles(state, day), f"{day}: projection and actual vs line")
        if svg:
            (out / "recap-chart.svg").write_text(svg, encoding="utf-8")
        print(json.dumps({"date": day, "misses": len(misses),
                          "open": sum(result(e) == "open" for e in singles(state, day))}))
    else:
        (out / "dashboard.html").write_text(dashboard(state, runs), encoding="utf-8")
        print(json.dumps({"days": len({e['slate_date'] for e in state.values()})}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
