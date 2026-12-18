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
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bet_ledger as bl  # noqa: E402

ET = ZoneInfo("America/New_York")
AGENTS = ("claude", "gpt")
COLORS = {"claude": "#257de0", "gpt": "#f47230"}   # categorical slots 1 and 2 (validated pair)
NAMES = {"claude": "Claude", "gpt": "GPT", "unattributed": "Unattributed (before agent tags)"}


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
    if e.get("conditions"):
        out.append("- Conditions: " + "; ".join(e["conditions"]))
    for r in e.get("reviews") or []:
        out.append(f"- Review {r['at'][11:16]} UTC: {r['action']}: {r.get('reason', '')}")
    if e.get("voided"):
        out.append(f"- Voided: {e['voided'].get('reason', '')}")
    return out


def runs_on(runs, day, agent):
    return [r for r in runs or [] if r.get("agent") == agent
            and datetime.fromisoformat(r["at"]).astimezone(ET).date().isoformat() == day]


def _short_error(text: str) -> str:
    """Reduce a raw CLI/JSON error to its human message (e.g. a usage-limit notice)."""
    m = re.search(r'"result"\s*:\s*"([^"]{3,200})"', text or "") or re.search(r'"api_error"\s*:\s*"([^"]+)"', text or "")
    text = m.group(1) if m else (text or "")
    return text if len(text) <= 160 else text[:157] + "..."


def _runs_text(runs) -> str:
    """Runs in time order; consecutive failures with the same error collapse into one line."""
    out, i = [], 0
    while i < len(runs):
        r = runs[i]
        if r["status"] != "failed":
            out.append(_run_line(r))
            i += 1
            continue
        msg, j = _short_error(r.get("summary", "")), i
        while j + 1 < len(runs) and runs[j + 1]["status"] == "failed" and _short_error(runs[j + 1].get("summary", "")) == msg:
            j += 1
        first, last = (datetime.fromisoformat(x["at"]).astimezone(ET).strftime("%I:%M %p").lstrip("0") for x in (r, runs[j]))
        when = first if i == j else f"{j - i + 1} failed runs {first} to {last}"
        out.append(f"{when} ET failed: {msg}" if i != j else f"{first} ET {(r.get('sport') or '').upper()} failed: {msg}")
        i = j + 1
    return "; ".join(out)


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


DASH_CSS = """
:root{color-scheme:light dark;--bg:light-dark(#f4f6fb,#070f26);--panel:light-dark(#fff,#0e1a3d);--ink:light-dark(#141a2b,#eef1f8);
 --t2:light-dark(#5a6275,#a3abc0);--b:light-dark(#dfe3ec,#24305a);--band:#0b1f4b;--acc:#e0115f;--c:#257de0;--g:#f47230}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Red Hat Text",system-ui,sans-serif;overflow-x:clip}
header{background:var(--band);color:#fff;padding:28px 16px 22px}header div,main{max-width:1240px;margin:0 auto}
main{padding:8px 16px 40px}
h1{font:700 clamp(28px,4vw,44px)/1.08 "Red Hat Display",system-ui,sans-serif;margin:0 0 6px}
h2{font:700 20px/1.2 "Red Hat Display",system-ui,sans-serif;margin:28px 0 8px}
header p{margin:0;color:#c9d3ee;font-size:14px}
.kpis{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px}.kpi{background:#ffffff14;border-radius:8px;padding:10px 14px}
.kpi b{display:block;font:700 26px/1.1 "Red Hat Display",system-ui,sans-serif}.kpi span{font-size:13px;color:#c9d3ee}
.muted{color:var(--t2);font-size:14px}.tabs{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}
.tabs button{border:1px solid var(--b);background:var(--panel);color:var(--ink);border-radius:6px;padding:8px 12px;min-height:40px;font:inherit;font-size:14px;cursor:pointer}
.tabs button[aria-selected=true]{border-color:var(--acc);box-shadow:inset 0 -3px 0 var(--acc);font-weight:600}
button:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.panel{background:var(--panel);border:1px solid var(--b);border-radius:10px;padding:12px 14px;margin:10px 0}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{border-bottom:1px solid var(--b);padding:5px 6px;text-align:left;vertical-align:top}
th{color:var(--t2);font-weight:500}.pick{border-top:1px solid var(--b);padding:10px 0}.pick:first-of-type{border-top:0}
.res-win{color:#0a8a3a;font-weight:700}.res-loss{color:var(--acc);font-weight:700}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px}
.scroll,.chart{overflow-x:auto}svg{max-width:100%;height:auto}.chart svg{color:var(--ink)}
@media(max-width:600px){table{font-size:13px}}
"""

DASH_JS = """
document.querySelectorAll('.tabs').forEach(t=>{t.addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;
 t.querySelectorAll('button').forEach(x=>x.setAttribute('aria-selected',x===b));
 document.querySelectorAll('[data-group="'+t.dataset.group+'"][data-key]').forEach(p=>p.hidden=p.dataset.key!==b.dataset.key);});});
"""


def _esc(x):
    return html.escape("" if x is None else str(x))


def trend_svg(days, series) -> str:
    if not days:
        return ""
    w, h, l, r, t, b = 900, 240, 44, 230, 16, 40
    sx = lambda i: l + (i / max(len(days) - 1, 1)) * (w - l - r)  # noqa: E731
    sy = lambda v: t + (1 - v) * (h - t - b)  # noqa: E731
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" font-size="11" '
           'font-family="system-ui,sans-serif"><title>Cumulative hit rate by agent</title>']
    for v in (0, .5, 1):
        out.append(f'<line x1="{l}" x2="{w - r}" y1="{sy(v)}" y2="{sy(v)}" stroke="#999" stroke-opacity=".35"/>'
                   f'<text x="{l - 6}" y="{sy(v) + 4}" text-anchor="end" fill="currentColor" opacity=".7">{v:.0%}</text>')
    for i in (0, len(days) - 1):
        out.append(f'<text x="{sx(i)}" y="{h - 14}" text-anchor="middle" fill="currentColor" opacity=".7">{days[i]}</text>')
    for a in series:
        pts = [(sx(i), sy(p["rate"]), p) for i, p in enumerate(series[a]) if p["rate"] is not None]
        if not pts:
            continue
        out.append(f'<polyline fill="none" stroke="{COLORS.get(a, "#888888")}" stroke-width="2" points="'
                   + " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts) + '"/>')
        for x, y, p in pts:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{COLORS.get(a, "#888888")}" stroke="#fff" stroke-width="2">'
                       f'<title>{NAMES[a]} through {p["day"]}: {p["win"]}-{p["loss"]} ({p["rate"]:.1%})</title></circle>')
        x, y, p = pts[-1]
        out.append(f'<text x="{x + 8}" y="{y + 4}" fill="currentColor">{NAMES[a]} {p["win"]}-{p["loss"]}</text>')
    out.append("</svg>")
    return "".join(out)


def dashboard(state, runs=None) -> str:
    days = sorted({e["slate_date"] for e in state.values()}, reverse=True)
    gen = datetime.now(ET).strftime("%Y-%m-%d %I:%M %p ET")
    latest = days[0] if days else "-"
    kp, heads = [], []
    for a in AGENTS:
        es = singles(state, agent=a)
        w, lo = sum(result(e) == "win" for e in es), sum(result(e) == "loss" for e in es)
        heads.append(f"{NAMES[a]} {w}-{lo}")
        kp.append(f"<div class='kpi'><b>{w}-{lo}</b><span><i class='sw' style='background:var(--{a[0]})'></i>{NAMES[a]} graded, all time</span></div>")
        kp.append(f"<div class='kpi'><b>{len(singles(state, latest, a))}</b><span>{NAMES[a]} picks on {latest}</span></div>")
    parts = [f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
             "<title>Picks dashboard</title><meta name='claude:search' content='A daily dashboard of sports picks from two "
             "agents, with a tab per day and per agent, projection versus line charts, results and hit rate over time and by "
             "the kind of evidence each pick cited. Like a betting tracker or prediction scorecard.'>"
             "<link rel='preconnect' href='https://fonts.googleapis.com'><link rel='stylesheet' href='https://fonts.googleapis.com/css2?"
             "family=Red+Hat+Display:wght@700&family=Red+Hat+Text:wght@400;600&display=swap'>"
             f"<style>{DASH_CSS}</style></head><body>",
             f"<header><div><h1>Graded so far: {_esc(', '.join(heads))}</h1>"
             f"<p>Private ledger, generated {gen}. Shadow evaluations: results describe the past and are not "
             "probabilities. No prices, edges or stake sizes.</p>"
             f"<div class='kpis'>{''.join(kp)}</div></div></header><main>"]
    # performance over time
    tdays, series = hit_series(state)
    parts += ["<h2>Hit rate over time</h2><div class='panel'><div class='chart'>", trend_svg(tdays, series), "</div>",
              "<div class='scroll'><table><tr><th>Agent</th><th>W-L-P</th><th>Void</th><th>Open</th><th>Hit rate</th></tr>"]
    for a in agents(state):
        es = singles(state, agent=a)
        r = defaultdict(int)
        for e in es:
            r[result(e)] += 1
        d = r["win"] + r["loss"]
        rate = f"{r['win'] / d:.1%} (n={d})" if d else "-"
        parts.append(f"<tr><td>{NAMES[a]}</td><td>{r['win']}-{r['loss']}-{r['push']}</td><td>{r['void']}</td>"
                     f"<td>{r['open']}</td><td>{rate}</td></tr>")
    parts.append("</table></div></div>")
    parts += ["<h2>Hit rate by factor kind</h2><p class='muted'>A pick counts once per factor kind and direction it cited. "
              "Toward = evidence for the pick; against = the counterargument it carried. Small n: read as a log, not a rate.</p>",
              "<div class='panel scroll'><table><tr><th>Agent</th><th>Factor kind</th><th>Direction</th><th>W-L</th><th>Hit rate (n)</th></tr>"]
    for f in factor_table(state):
        parts.append(f"<tr><td>{_esc(NAMES.get(f['agent'], f['agent']))}</td><td>{_esc(f['kind'])}</td><td>{_esc(f['points'])}</td>"
                     f"<td>{f['win']}-{f['loss']}</td><td>{f['rate']:.1%} (n={f['win'] + f['loss']})</td></tr>")
    parts.append("</table></div>")
    errs = bl.projection_errors(state)
    if errs:
        parts += ["<h2>Projection error</h2><div class='panel scroll'><table><tr><th>Group</th><th>n</th><th>Mean error</th><th>MAE</th><th>Right side of line</th></tr>"]
        parts += [f"<tr><td>{_esc(k)}</td><td>{r['n']}</td><td>{r['mean_error']}</td><td>{r['mean_abs_error']}</td>"
                  f"<td>{_esc(r['projection_side_right'])}</td></tr>" for k, r in sorted(errs.items())]
        parts.append("</table></div>")
    # per day, per agent
    parts.append("<h2>By day</h2><div class='tabs' data-group='day'>")
    parts += [f"<button data-key='{d}' aria-selected='{str(i == 0).lower()}'>{d}</button>" for i, d in enumerate(days)]
    parts.append("</div>")
    for i, d in enumerate(days):
        parts.append(f"<section data-group='day' data-key='{d}'{'' if i == 0 else ' hidden'}>")
        parts.append(f"<div class='tabs' data-group='agent-{d}'>")
        parts += [f"<button data-key='{a}' aria-selected='{str(j == 0).lower()}'>{NAMES[a]} ({len(singles(state, d, a))})</button>"
                  for j, a in enumerate(agents(state, d))]
        parts.append("</div>")
        for j, a in enumerate(agents(state, d)):
            es = sorted(singles(state, d, a), key=lambda e: (e["sport"], game_label(e)))
            parts.append(f"<div class='panel' data-group='agent-{d}' data-key='{a}'{'' if j == 0 else ' hidden'}>")
            day_runs = None if runs is None else runs_on(runs, d, a)
            if not es:
                parts.append(f"<p class='muted'>{_esc(no_picks_text(NAMES[a], d, day_runs))}</p></div>")
                continue
            if day_runs:
                parts.append(f"<p class='muted'>Runs: {_esc(_runs_text(day_runs))}</p>")
            svg = cushion_svg(state, es, f"{NAMES[a]} {d}: projection and actual vs line")
            if svg:
                parts.append(f"<div class='chart'>{svg}</div>")
            for e in es:
                s = e.get("settlement") or {}
                proj = e.get("projection") or {}
                parts.append("<div class='pick'>"
                             f"<b>{_esc(bl.describe(e, state))}</b> <span class='muted'>· {_esc(e['sport'].upper())} {_esc(game_label(e))} · "
                             f"{_esc(e['stance'])}{' · <b>' + _esc(e['status']) + '</b>' if e.get('status') in ('watchlist', 'conditional') else ''} · result: <span class='res-{_esc(result(e))}'>{_esc(result(e))}</span>"
                             f"{' (actual ' + _esc(s.get('actual')) + ')' if s.get('actual') is not None else ''} · {_esc(e['id'])}</span>"
                             + (f"<div>Projection {_esc(proj.get('value'))} vs line {_esc(e['selection'].get('line'))}: {_esc(proj.get('method'))}</div>" if proj else "")
                             + (f"<div><b>Conditions</b> {_esc('; '.join(e['conditions']))}</div>" if e.get("conditions") else "")
                             + f"<div><b>Why</b> {_esc(e['reason'])}</div><div><b>Against</b> {_esc(e['counterargument'])}</div>"
                             f"<div><b>Would change the view</b> {_esc(e['falsifier'])}</div>"
                             + "".join(f"<div class='muted'>Review {_esc(r['at'][:16])}: {_esc(r['action'])}: {_esc(r.get('reason'))}</div>"
                                       for r in e.get("reviews") or [])
                             + "</div>")
            parts.append("</div>")
        parts.append("</section>")
    parts.append(f"</main><script>{DASH_JS}</script></body></html>")
    return "\n".join(parts)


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
