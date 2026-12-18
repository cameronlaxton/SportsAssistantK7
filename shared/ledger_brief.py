"""Readable views of the private suggestion ledger: evening brief, morning recap, dashboard.

    python ledger_brief.py --ledger L brief     [--date D] --out DIR   brief.md + brief-chart.svg
    python ledger_brief.py --ledger L recap     [--date D] --out DIR   recap.md (+ misses.json)
    python ledger_brief.py --ledger L dashboard              --out DIR   dashboard.html

Read-only: never writes the ledger. Output holds private ledger contents, so write it outside
this public repository (a temp folder) and never commit it here.

Every number comes from the ledger. "Cushion" is how far a number sits from the line on the side
picked: positive means it clears the line in the pick's favour. For a spread the projection is read
as the picked team's margin (cushion = margin + line); for over/under it is the stat or total.
No prices, edges or stake sizes are computed.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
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


def dashboard_data(state, runs=None) -> dict:
    """Everything the dashboard draws, as plain JSON. Every value comes from the ledger or run records."""
    today = datetime.now(ET).date()
    all_agents = agents(state)
    days = sorted({e["slate_date"] for e in state.values()}, reverse=True)
    singles_all = singles(state)
    totals = {}
    for a in all_agents:
        es = singles(state, agent=a)
        r = defaultdict(int)
        for e in es:
            r[result(e)] += 1
        recent = [e for e in es if e["slate_date"] >= (today.toordinal() and
                  datetime.fromordinal(today.toordinal() - 6).date().isoformat())]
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
        generated=datetime.now(ET).strftime("%b %d, %Y %I:%M %p ET").replace(" 0", " "),
        agents=[dict(key=a, name=NAMES.get(a, a)) for a in all_agents], totals=totals, graded_days=graded_days,
        daily=daily, markets=[dict(agent=k[0], market=k[1], **v) for k, v in sorted(markets.items())],
        factors=factors, picks=picks, recent=graded, days=days, runs=day_runs, no_picks=no_picks,
        errors=bl.projection_errors(state))


DASH_CSS = """
:root{color-scheme:light dark;--bg:light-dark(#f3f5fa,#070f26);--panel:light-dark(#ffffff,#0e1a3d);
 --ink:light-dark(#121829,#eef1f8);--t2:light-dark(#5a6275,#a3abc0);--line:light-dark(#e3e7ef,#22305a);
 --band:#0b1f4b;--acc:#e0115f;--claude:light-dark(#257de0,#338ced);--gpt:light-dark(#f47230,#e76624);--unattributed:light-dark(#7c8494,#8d95a5);
 --unattributed:light-dark(#8a8f99,#9c9c9c);--win:light-dark(#0a7d34,#2fbf63);--loss:light-dark(#d0104f,#f0507f);
 --push:light-dark(#8a8f99,#9c9c9c)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Red Hat Text",system-ui,sans-serif;overflow-x:clip}
header{background:var(--band);color:#fff;padding:28px 16px 26px}
.wrap{max-width:1240px;margin:0 auto;padding:0 16px}
header .wrap{padding:0}
h1{font:700 clamp(28px,4.2vw,46px)/1.06 "Red Hat Display",system-ui,sans-serif;margin:0 0 8px;letter-spacing:-.01em}
h2{font:700 22px/1.2 "Red Hat Display",system-ui,sans-serif;margin:34px 0 12px}
h3{font:600 15px/1.3 "Red Hat Text",system-ui,sans-serif;margin:0 0 10px;color:var(--t2)}
.sub{margin:0;color:#c9d3ee;font-size:14px;max-width:70ch}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:20px}
.kpi{background:#ffffff12;border:1px solid #ffffff1f;border-radius:10px;padding:12px 14px}
.kpi b{display:block;font:700 30px/1.05 "Red Hat Display",system-ui,sans-serif}
.kpi span{font-size:13px;color:#c9d3ee}.kpi i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:16px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px}
.chart{position:relative;height:260px}.chart.tall{height:320px}
.chart:has(table){overflow:auto}.chart th{position:sticky;top:0;background:var(--panel)}
.empty{display:grid;place-items:center;height:100%;color:var(--t2);font-size:14px;text-align:center;padding:0 12px}
.note{color:var(--t2);font-size:13px;margin:8px 0 0}
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.tabs button{font:inherit;font-size:14px;border:1px solid var(--line);background:var(--panel);color:var(--ink);
 border-radius:999px;padding:8px 14px;min-height:40px;cursor:pointer}
.tabs select{font:inherit;font-size:16px;border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:999px;padding:6px 12px;min-height:40px}
.tabs button[aria-selected=true]{background:var(--band);border-color:var(--band);color:#fff;font-weight:600}
button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:8px 8px;text-align:left;vertical-align:top}
th{color:var(--t2);font-weight:500;font-size:13px}td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.chip{display:inline-block;font-size:12px;font-weight:600;border-radius:999px;padding:2px 9px;line-height:1.5;white-space:nowrap}
.r-win{background:color-mix(in srgb,var(--win) 16%,transparent);color:var(--win)}
.r-loss{background:color-mix(in srgb,var(--loss) 14%,transparent);color:var(--loss)}
.r-open,.r-push,.r-void{background:color-mix(in srgb,var(--push) 16%,transparent);color:var(--t2)}
.tag{display:inline-block;font-size:12px;border:1px solid var(--line);border-radius:6px;padding:1px 7px;color:var(--t2);margin-right:4px}
.tag.cond{border-color:var(--acc);color:var(--acc);font-weight:600}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;vertical-align:1px}
.picks{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,360px),1fr));gap:12px}
.pick{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:8px}
.pick .top{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}
.pick .name{font:700 16px/1.3 "Red Hat Display",system-ui,sans-serif}
.pick .meta{font-size:13px;color:var(--t2)}
.pick p{margin:0;font-size:14px}.pick p b{font-weight:600}
.cond-line{font-size:13px;color:var(--acc);font-weight:600}
.bar{position:relative;height:22px;background:var(--bg);border-radius:6px;overflow:hidden}
.bar .mid{position:absolute;left:50%;top:0;bottom:0;width:1px;background:var(--t2);opacity:.6}
.bar .fill{position:absolute;top:5px;bottom:5px;border-radius:4px}
.bar .act{position:absolute;top:3px;width:16px;height:16px;margin-left:-8px;border-radius:50%;background:var(--ink);border:2px solid var(--panel)}
.barlab{display:flex;justify-content:space-between;font-size:12px;color:var(--t2)}
details summary{cursor:pointer;font-size:13px;color:var(--t2)}
.runs ul{margin:8px 0 0;padding-left:18px}.runs li{margin:2px 0}.runs{font-size:13px;color:var(--t2);background:var(--panel);border:1px dashed var(--line);border-radius:10px;padding:10px 12px;margin:0 0 12px}
footer{color:var(--t2);font-size:13px;padding:30px 16px 40px;max-width:1240px;margin:0 auto}
@media(max-width:600px){table{font-size:13px}.chart{height:230px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

DASH_JS = r"""
{
const D = JSON.parse(document.getElementById('dash-data').textContent);
const $ = (s, r = document) => r.querySelector(s);
const el = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
const name = k => (D.agents.find(a => a.key === k) || {name: k}).name;
const probe = document.createElement('i'); probe.style.display = 'none'; document.body.append(probe);
const resolve = v => { probe.style.color = ''; probe.style.color = v; return getComputedStyle(probe).color; };   // light-dark() -> rgb()
const color = k => resolve(`var(--${k}, var(--unattributed))`);
const fade = (c, a) => c.replace(/^rgb\(([^)]+)\)$/, `rgba($1, ${a})`);
const rate = (w, l) => (w + l) ? Math.round(100 * w / (w + l)) + '%' : '-';
const fmtDay = d => new Date(d + 'T12:00:00').toLocaleDateString(undefined, {month: 'short', day: 'numeric'});
const charts = [];

function empty(box, msg) { box.replaceChildren(el('div', 'empty', msg)); }
function chart(box, cfg) {
  const c = document.createElement('canvas'); box.replaceChildren(c);
  charts.push(new Chart(c, cfg));
}
function base() {
  const ink = resolve('var(--t2)'), grid = resolve('var(--line)');
  Chart.defaults.font.family = '"Red Hat Text", system-ui, sans-serif';
  Chart.defaults.color = ink;
  return {grid, ink};
}

function chartTable(id, headers, rows) {
  const box = $(id);
  if (!rows.length) return empty(box, 'No results to show yet.');
  const table = el('table');
  for (const cells of [headers, ...rows]) {
    const tr = el('tr');
    cells.forEach((value, i) => tr.append(el(cells === headers ? 'th' : 'td', i >= cells.length - 2 ? 'num' : null, value)));
    table.append(tr);
  }
  box.replaceChildren(table);
}

function performanceTables(series, pts) {
  const daily = [], trend = [];
  for (let i = D.graded_days.length - 1; i >= 0; i--) {
    for (const {key, totals} of series) {
      const d = D.daily[key][i], [w, l] = totals[i];
      daily.push([d.day, name(key), d.win, d.loss]);
      if (w + l) trend.push([d.day, name(key), `${w}-${l}`, (100 * w / (w + l)).toFixed(1) + '%']);
    }
  }
  chartTable('#c-trend', ['Through', 'Agent', 'W-L', 'Hit rate'], trend);
  chartTable('#c-daily', ['Slate', 'Agent', 'Wins', 'Losses'], daily);
  chartTable('#c-market', ['Market', 'Agent', 'W-L', 'Hit rate'],
    D.markets.map(m => [m.market, name(m.agent), `${m.win}-${m.loss}`, rate(m.win, m.loss)]));
  chartTable('#c-scatter', ['Slate', 'Agent', 'Pick', 'Projected', 'Actual'],
    pts.map(p => [p.day, name(p.agent), p.pick, p.proj_pct + '%', p.actual_pct + '%']));
}

function drawCharts() {
  charts.splice(0).forEach(c => c.destroy());
  const keys = D.agents.map(a => a.key);
  const series = keys.filter(k => D.daily[k].some(d => d.win + d.loss)).map(key => {
    let w = 0, l = 0;
    const totals = D.daily[key].map(d => { w += d.win; l += d.loss; return [w, l]; });
    return {key, totals};
  });
  const pts = D.picks.filter(p => p.proj_pct != null && p.actual_pct != null && p.unit === '%');
  if (!window.Chart) return performanceTables(series, pts);
  const {grid} = base();
  // 1. cumulative hit rate by agent
  const cum = $('#c-trend');
  if (!D.graded_days.length) empty(cum, 'No graded picks yet. The line starts after the first results are graded.');
  else chart(cum, {type: 'line', data: {labels: D.graded_days.map(fmtDay), datasets: series.map(({key, totals}) => {
      const rates = totals.map(([w, l]) => (w + l) ? +(100 * w / (w + l)).toFixed(1) : null);
      return {label: name(key), data: rates, borderColor: color(key), backgroundColor: color(key), borderWidth: 2, pointRadius: 4, pointHoverRadius: 6, spanGaps: true, tension: .25, _n: totals};
    })},
    options: {responsive: true, maintainAspectRatio: false, interaction: {mode: 'index', intersect: false},
      scales: {y: {min: 0, max: 100, ticks: {callback: v => v + '%'}, grid: {color: grid}}, x: {grid: {display: false}}},
      plugins: {legend: {position: 'bottom', labels: {usePointStyle: true, boxWidth: 8, boxHeight: 8}},
        tooltip: {callbacks: {label: c => { const n = c.dataset._n[c.dataIndex]; return `${c.dataset.label}: ${c.formattedValue}% (${n[0]}-${n[1]})`; }}}}}});
  // 2. daily record (wins up, losses down) per agent
  const dly = $('#c-daily');
  if (!D.graded_days.length) empty(dly, 'Daily results appear here once games are graded.');
  else chart(dly, {type: 'bar', data: {labels: D.graded_days.map(fmtDay), datasets: series.flatMap(({key: k}) => [
      {label: name(k) + ' wins', data: D.daily[k].map(d => d.win), backgroundColor: color(k), stack: k, borderRadius: 4, borderSkipped: false, maxBarThickness: 44},
      {label: name(k) + ' losses', data: D.daily[k].map(d => -d.loss), backgroundColor: fade(color(k), .35), stack: k, borderRadius: 4, borderSkipped: false, maxBarThickness: 44}])},
    options: {responsive: true, maintainAspectRatio: false,
      scales: {y: {ticks: {precision: 0, callback: v => Math.abs(v)}, grid: {color: grid}}, x: {grid: {display: false}}},
      plugins: {legend: {position: 'bottom', labels: {boxWidth: 10}}, tooltip: {callbacks: {label: c => `${c.dataset.label}: ${Math.abs(c.raw)}`}}}}});
  // 3. hit rate by market, horizontal bars with n
  const mk = $('#c-market');
  if (!D.markets.length) empty(mk, 'No graded picks by market yet.');
  else {
    const labels = [...new Set(D.markets.map(m => m.market))];
    chart(mk, {type: 'bar', data: {labels, datasets: keys.filter(k => D.markets.some(m => m.agent === k)).map(k => ({label: name(k), backgroundColor: color(k), borderRadius: 4, maxBarThickness: 26,
        data: labels.map(l => { const m = D.markets.find(x => x.agent === k && x.market === l); return m ? Math.round(100 * m.win / (m.win + m.loss)) : null; }),
        _n: labels.map(l => { const m = D.markets.find(x => x.agent === k && x.market === l); return m ? [m.win, m.loss] : null; })}))},
      options: {indexAxis: 'y', responsive: true, maintainAspectRatio: false,
        scales: {x: {min: 0, max: 100, ticks: {callback: v => v + '%'}, grid: {color: grid}}, y: {grid: {display: false}}},
        plugins: {legend: {position: 'bottom', labels: {boxWidth: 10}}, tooltip: {callbacks: {label: c => { const n = c.dataset._n[c.dataIndex]; return n ? `${c.dataset.label}: ${c.raw}% (${n[0]}-${n[1]})` : ''; }}}}}});
  }
  // 4. projection cushion vs actual cushion
  const sc = $('#c-scatter');
  if (!pts.length) empty(sc, 'Needs graded picks that carried a projection. Points land here as results come in.');
  else chart(sc, {type: 'scatter', data: {datasets: keys.filter(k => pts.some(p => p.agent === k)).map(k => ({label: name(k), backgroundColor: color(k), pointRadius: 6, pointHoverRadius: 8,
      data: pts.filter(p => p.agent === k).map(p => ({x: p.proj_pct, y: p.actual_pct, p}))}))},
    options: {responsive: true, maintainAspectRatio: false,
      scales: {x: {suggestedMin: Math.min(0, ...pts.map(p => p.proj_pct)), suggestedMax: Math.max(0, ...pts.map(p => p.proj_pct)), title: {display: true, text: 'Projected cushion (% of line)'}, grid: {color: c => c.tick.value === 0 ? resolve('var(--t2)') : grid}},
               y: {suggestedMin: Math.min(0, ...pts.map(p => p.actual_pct)), suggestedMax: Math.max(0, ...pts.map(p => p.actual_pct)), title: {display: true, text: 'Actual cushion (% of line)'}, grid: {color: c => c.tick.value === 0 ? resolve('var(--t2)') : grid}}},
      plugins: {legend: {position: 'bottom', labels: {usePointStyle: true, boxWidth: 8, boxHeight: 8}},
        tooltip: {callbacks: {label: c => `${c.raw.p.pick}: projected ${c.raw.x}%, actual ${c.raw.y}% (${c.raw.p.result})`}}}}});
}

function kpis() {
  const box = $('#kpis');
  D.agents.filter(a => a.key !== 'unattributed' || D.totals[a.key].picks).forEach(a => {
    const t = D.totals[a.key];
    const k1 = el('div', 'kpi'); const b1 = el('b', null, `${t.win}-${t.loss}${t.push ? '-' + t.push : ''}`);
    const s1 = el('span'); const sw = el('i'); sw.style.background = color(a.key); s1.append(sw, `${a.name} graded · ${rate(t.win, t.loss)}`);
    k1.append(b1, s1);
    const k2 = el('div', 'kpi'); k2.append(el('b', null, `${t.last7.win}-${t.last7.loss}`), el('span', null, `${a.name} last 7 days · ${t.open} open`));
    box.append(k1, k2);
  });
}

function resultChip(r) { return el('span', 'chip r-' + r, r); }

function recentTable() {
  const box = $('#recent');
  if (!D.recent.length) { box.append(el('p', 'note', 'No graded picks yet.')); return; }
  const t = el('table'); const head = el('tr');
  ['Slate', 'Agent', 'Pick', 'Line', 'Proj', 'Actual', 'Result'].forEach((h, i) => head.append(el('th', i >= 3 && i <= 5 ? 'num' : null, h)));
  t.append(head);
  D.recent.forEach(p => {
    const tr = el('tr');
    const ag = el('td'); const d = el('span', 'dot'); d.style.background = color(p.agent); ag.append(d, name(p.agent));
    const pk = el('td'); pk.append(el('div', null, p.pick), el('div', 'note', p.game));
    const rs = el('td'); rs.append(resultChip(p.result));
    tr.append(el('td', null, fmtDay(p.day)), ag, pk, el('td', 'num', p.line ?? ''), el('td', 'num', p.projection ?? ''), el('td', 'num', p.actual ?? ''), rs);
    t.append(tr);
  });
  box.append(t);
}

function cushionBar(p) {
  const vals = [p.proj_pct, p.actual_pct].filter(v => v != null).map(Math.abs);
  const labels = [];
  if (p.projection != null) labels.push(p.line == null ? `Projected margin ${p.projection}` : `proj ${p.projection} vs ${p.line}`);
  if (p.actual != null) labels.push(p.line == null ? `Final score ${p.actual}` : `actual ${p.actual}`);
  if (!vals.length) return el('div', 'meta', labels.join(' · '));
  const wrap = el('div');
  const span = Math.max(p.unit === '%' ? 20 : 5, ...vals) * 1.15;
  const bar = el('div', 'bar'); bar.append(el('div', 'mid'));
  if (p.proj_pct != null) {
    const f = el('div', 'fill'); const w = 50 * Math.abs(p.proj_pct) / span;
    f.style.width = Math.max(w, .8) + '%'; f.style.left = (p.proj_pct >= 0 ? 50 : 50 - w) + '%'; f.style.background = color(p.agent);
    bar.append(f);
  }
  if (p.actual_pct != null) { const a = el('div', 'act'); a.style.left = (50 + 50 * p.actual_pct / span) + '%'; bar.append(a); }
  const lab = el('div', 'barlab');
  lab.append(el('span', null, 'misses line'), el('span', null, labels.join(' · ')), el('span', null, 'clears line'));
  bar.title = `Projection ${p.proj_pct ?? '-'}${p.unit} past the line` + (p.actual_pct != null ? `; actual ${p.actual_pct}${p.unit}` : '');
  wrap.append(bar, lab);
  return wrap;
}

function pickCard(p) {
  const c = el('article', 'pick');
  const top = el('div', 'top'); const left = el('div');
  left.append(el('div', 'name', p.pick), el('div', 'meta', `${p.sport} · ${p.game}${p.book ? ' · ' + p.book : ''}`));
  top.append(left, resultChip(p.result)); c.append(top);
  const tags = el('div'); tags.append(el('span', 'tag', p.stance));
  if (p.status === 'conditional' || p.status === 'watchlist') tags.append(el('span', 'tag' + (p.status === 'conditional' ? ' cond' : ''), p.status));
  c.append(tags);
  if (p.conditions.length) c.append(el('div', 'cond-line', 'Only if: ' + p.conditions.join('; ')));
  if (p.projection != null || p.actual != null) c.append(cushionBar(p));
  const why = el('p'); why.append(el('b', null, 'Why '), p.reason || ''); c.append(why);
  const ag = el('p'); ag.append(el('b', null, 'Against '), p.against || ''); c.append(ag);
  const det = el('details'); det.append(el('summary', null, 'What would change the view, method, id'));
  det.append(el('p', null, p.falsifier || ''), el('p', 'note', p.method ? 'Projection: ' + p.method : ''), el('p', 'note', p.id));
  p.reviews.forEach(r => det.append(el('p', 'note', `Review ${r.at}: ${r.action}. ${r.reason || ''}`)));
  c.append(det);
  return c;
}

function tabs(container, items, onPick) {
  const bar = el('div', 'tabs'); bar.setAttribute('role', 'tablist');
  items.forEach((it, i) => { const b = el('button', null, it.label); b.type = 'button'; b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', i === 0);
    b.addEventListener('click', () => { bar.querySelectorAll('button').forEach(x => x.setAttribute('aria-selected', x === b)); onPick(it.key); }); bar.append(b); });
  container.append(bar);
}

function slate() {
  const box = $('#slate'); if (!D.days.length) { box.append(el('p', 'note', 'No picks logged yet.')); return; }
  const body = el('div'); let day = D.days[0], agent = D.agents[0].key;
  const agentsFor = d => D.agents.filter(a => a.key !== 'unattributed' || D.picks.some(p => p.day === d && p.agent === a.key));
  const agentBar = el('div');
  const render = () => {
    body.replaceChildren();
    const ps = D.picks.filter(p => p.day === day && p.agent === agent).sort((a, b) => (a.status === 'conditional') - (b.status === 'conditional') || a.game.localeCompare(b.game));
    const run = (D.runs[day] || {})[agent];
    if (!ps.length) { body.append(el('div', 'runs', (D.no_picks[day] || {})[agent] || 'No picks logged.')); return; }
    if (run) {
      const fails = run.filter(r => / failed/.test(r)).length;
      const dt = el('details', 'runs'); const sm = el('summary', null, `${run.length} run note${run.length > 1 ? 's' : ''}` + (fails ? ` · ${fails} with failures` : ''));
      const ul = el('ul'); run.forEach(r => ul.append(el('li', null, r))); dt.append(sm, ul); body.append(dt);
    }
    const grid = el('div', 'picks'); ps.forEach(p => grid.append(pickCard(p))); body.append(grid);
  };
  const renderAgents = () => {
    agentBar.replaceChildren();
    const list = agentsFor(day), count = k => D.picks.filter(p => p.day === day && p.agent === k).length;
    if (!list.some(a => a.key === agent) || (!count(agent) && list.some(a => count(a.key)))) agent = (list.find(a => count(a.key)) || list[0]).key;
    tabs(agentBar, list.map(a => ({key: a.key, label: `${a.name} · ${D.picks.filter(p => p.day === day && p.agent === a.key).length}`})), k => { agent = k; render(); });
    agentBar.querySelectorAll('button').forEach((b, i) => b.setAttribute('aria-selected', list[i].key === agent));
  };
  const pick = d => { day = d; renderAgents(); render(); };
  tabs(box, D.days.slice(0, 10).map(d => ({key: d, label: fmtDay(d)})), d => { if (older) older.value = ''; pick(d); });
  let older = null;
  if (D.days.length > 10) {                       // every older slate stays reachable
    older = el('select'); older.id = 'older-days'; older.setAttribute('aria-label', 'Older days');
    older.append(el('option', null, 'Older days')); older.options[0].value = '';
    D.days.slice(10).forEach(d => { const o = el('option', null, fmtDay(d) + ', ' + d.slice(0, 4)); o.value = d; older.append(o); });
    older.addEventListener('change', () => { if (!older.value) return;
      box.querySelectorAll('.tabs')[0].querySelectorAll('button').forEach(b => b.setAttribute('aria-selected', false)); pick(older.value); });
    box.querySelector('.tabs').append(older);
  }
  box.append(agentBar, body); renderAgents(); render();
}

function errorTable() {
  const box = $('#errors');
  const rows = Object.entries(D.errors).map(([k, r]) => [k.split(' / '), r]).filter(([parts]) => parts.length === 3)
    .sort((a, b) => a[0].join().localeCompare(b[0].join()));
  if (!rows.length) { box.append(el('p', 'note', 'No settled picks with projections yet.')); return; }
  const t = el('table'); const h = el('tr');
  ['Agent', 'Stat', 'n', 'Mean error', 'MAE', 'Projection on right side'].forEach((x, i) => h.append(el('th', i >= 2 ? 'num' : null, x))); t.append(h);
  rows.forEach(([[agent, sport, stat], r]) => { const tr = el('tr'); const ag = el('td'); const d = el('span', 'dot'); d.style.background = color(agent); ag.append(d, name(agent));
    tr.append(ag, el('td', null, `${sport.toUpperCase()} ${stat.replace(/_/g, ' ')}`), el('td', 'num', r.n), el('td', 'num', r.mean_error),
      el('td', 'num', r.mean_abs_error), el('td', 'num', r.projection_side_right ?? '-')); t.append(tr); });
  box.append(t);
}

function factorTable() {
  const box = $('#factors');
  if (!D.factors.length) { box.append(el('p', 'note', 'No graded picks yet.')); return; }
  const t = el('table'); const h = el('tr');
  ['Agent', 'Factor kind', 'Direction', 'W-L', 'Hit rate'].forEach((x, i) => h.append(el('th', i >= 3 ? 'num' : null, x))); t.append(h);
  D.factors.forEach(f => { const tr = el('tr'); const ag = el('td'); const d = el('span', 'dot'); d.style.background = color(f.agent); ag.append(d, name(f.agent));
    tr.append(ag, el('td', null, f.kind.replace(/_/g, ' ')), el('td', null, f.points), el('td', 'num', `${f.win}-${f.loss}`), el('td', 'num', `${Math.round(100 * f.rate)}% (n=${f.win + f.loss})`)); t.append(tr); });
  box.append(t);
}

$('#gen').textContent = D.generated;
kpis(); recentTable(); errorTable(); slate(); factorTable(); drawCharts();
const mq = matchMedia('(prefers-color-scheme: dark)'); mq.addEventListener?.('change', drawCharts);
new MutationObserver(drawCharts).observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});
}
"""


def dashboard(state, runs=None) -> str:
    data = json.dumps(dashboard_data(state, runs), default=str).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Picks dashboard</title>
<meta name="claude:search" content="A daily scorecard of sports picks from two agents: record and hit rate over time, results by market, projection versus actual, recent graded picks, and each day's picks with their reasoning. Like a betting tracker or prediction scorecard.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@700&family=Red+Hat+Text:wght@400;500;600&display=swap">
<style>{DASH_CSS}</style></head><body>
<header><div class="wrap"><h1>Picks scorecard</h1>
<p class="sub">Every pick both agents logged, graded against the line. Updated <span id="gen"></span>. Results describe the past; they are not probabilities. No prices, edges or stake sizes.</p>
<div class="kpis" id="kpis"></div></div></header>
<main class="wrap">
<h2>Recent performance</h2>
<div class="grid">
 <section class="card"><h3>Cumulative hit rate</h3><div class="chart" id="c-trend"></div></section>
 <section class="card"><h3>Daily record</h3><div class="chart" id="c-daily"></div></section>
 <section class="card"><h3>Hit rate by market</h3><div class="chart" id="c-market"></div></section>
 <section class="card"><h3>Projection vs result (props and totals)</h3><div class="chart" id="c-scatter"></div>
  <p class="note">Positive values show how far the projection or result cleared the line, as a percentage of the line.</p></section>
</div>
<h2>Latest results</h2>
<div class="card scroll" id="recent"></div>
<h2>Projection accuracy</h2>
<div class="card scroll" id="errors"><p class="note" style="margin:0 0 8px">Settled picks that carried a numeric projection. Error = actual minus projection; MAE = mean absolute error.</p></div>
<h2>Picks by day</h2>
<div id="slate"></div>
<h2>Hit rate by factor kind</h2>
<div class="card scroll" id="factors"><p class="note" style="margin:0 0 8px">A pick counts once for each factor kind and direction it cited. Small samples: read as a log, not a rate.</p></div>
</main>
<footer>Bars on each pick show how far the projection sits past the line on the side picked (props and totals as % of the line, spreads in points); the dot is the actual result once graded.</footer>
<script id="dash-data" type="application/json">{data}</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<script>{DASH_JS}</script>
</body></html>"""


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
