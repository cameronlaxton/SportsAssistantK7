"""Readable views of the private suggestion ledger: evening brief, morning recap, dashboard.

    python ledger_brief.py --ledger L brief     [--date D] --out DIR   brief.md + brief-chart.svg
    python ledger_brief.py --ledger L recap     [--date D] --out DIR   recap.md (+ misses.json)
    python ledger_brief.py --ledger L dashboard              --out DIR   dashboard.html
        [--history nba=LOGS.json --history nfl=LOGS.json]   pre-pick player history from the game-log builders
        [--attribute ID=AGENT]                              credit an entry with no author, in this build only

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
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bet_ledger as bl  # noqa: E402

ET = ZoneInfo("America/New_York")
AGENTS = ("claude", "gpt")
COLORS = {"claude": "#257de0", "gpt": "#f47230"}   # categorical slots 1 and 2 (validated pair)
NAMES = {"claude": "Claude", "gpt": "GPT"}


def agent_of(e) -> str | None:
    """Claude or GPT. Anything else is an unresolved author: see data_issues()."""
    a = e.get("agent")
    return a if a in AGENTS else None


def agents(state=None, day=None):
    """Claude and GPT are the only agent categories."""
    return list(AGENTS)


def data_issues(state) -> list[dict]:
    """Entries whose author is not Claude or GPT. They are kept out of every agent view and listed instead."""
    return [dict(id=e["id"], issue="author is not recorded as claude or gpt", agent=e.get("agent"))
            for e in state.values() if agent_of(e) is None]


def apply_attribution(state, overrides: dict) -> list[dict]:
    """Set the author of named entries in memory only (never written to the ledger). Only a missing author can be
    filled in; an entry already credited to another agent is an error, and an already correct one is a no-op.
    Ids, grades and history stay as stored."""
    applied = []
    for eid, agent in overrides.items():
        if agent not in AGENTS:
            raise ValueError(f"--attribute {eid}: agent must be one of {AGENTS}, not {agent!r}")
        e = state.get(eid)
        if e is None:
            raise ValueError(f"--attribute {eid}: no such entry in the ledger")
        if e.get("agent") == agent:
            continue
        if e.get("agent"):
            raise ValueError(f"--attribute {eid}: already credited to {e['agent']}")
        e["agent"] = agent
        applied.append(dict(id=eid, agent=agent))
    return applied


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


def unchecked(e) -> list[str]:
    """Players the latest review could not check, so the pick stands unconfirmed."""
    return ((e.get("reviews") or [{}])[-1]).get("unchecked") or []


def _pick_block(e, state) -> list[str]:
    price = e.get("price") or {}
    book = f", {price['book']}" if price.get("book") else ""
    proj = e.get("projection") or {}
    out = [f"**{bl.describe(e, state)}{book}** · {e['sport'].upper()} {game_label(e)} · {e['stance']}"
           f"{' · ' + e['status'] if e.get('status') in ('watchlist', 'conditional') else ''}"
           f"{' · unconfirmed' if unchecked(e) else ''} · `{e['id']}`"]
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
    if back := e.get("reinstated"):
        out.append(f"- Reinstated {back['at'][11:16]} UTC: {back['reason']}")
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
    if gaps := r.get("gaps"):
        body += f", {len(gaps)} gap{'s' if len(gaps) != 1 else ''}: " + "; ".join(g.rstrip(".") for g in gaps[:3])
        body += "; ..." if len(gaps) > 3 else ""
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
        if off := [e for e in es if e.get("voided")]:
            lines += ["Void, so in no record:"] + [
                f"- `{e['id']}` {bl.describe(e, state)}: {e['voided'].get('reason', '')}"
                + (f" (would have been a {e['settlement']['result']})" if e.get("settlement") else "")
                for e in off] + [""]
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


STAT_NAMES = {"ra": "rebounds + assists", "pra": "points + rebounds + assists", "pr": "points + rebounds",
              "pa": "points + assists", "threes": "3-pointers made"}


# ---------------------------------------------------------------- pre-pick player history

_SUFFIX = {"jr", "sr", "ii", "iii", "iv", "v"}


def _name_key(name: str) -> tuple[str, str]:
    """(first initial, surname): 'Justin Herbert' and 'J.Herbert', 'Kelly Oubre Jr.' and 'Kelly Oubre' agree.
    A key can be shared; pick_history() also requires the player's team to be in the pick's game."""
    parts = [p.strip(".'") for p in re.sub(r"[^a-z.' ]", "", str(name).lower()).replace(".", ". ").split()]
    parts = [p for p in parts if p and p not in _SUFFIX]
    return (parts[0][0], parts[-1]) if len(parts) > 1 else ("", parts[0] if parts else "")


def _aware_dt(stamp) -> datetime | None:
    try:
        dt = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else None


def _game_day(g) -> str | None:
    """Game date (ET) of a game-log record. Both builders store a conservative `completed_at` (start + 3-4 h,
    or date + 33 h without a schedule) and the game's weekday, so the date is whichever of the completion
    date and the day before carries that weekday."""
    done = _aware_dt(g.get("completed_at"))
    if done is None:
        return None
    day, weekday = done.astimezone(ET).date(), (g.get("context") or {}).get("weekday")
    for d in (day, day - timedelta(days=1)):
        if not weekday or d.strftime("%A") == weekday:
            return d.isoformat()
    return None


def load_history(specs) -> dict:
    """Game logs written by nba_game_logs.py / nfl_game_logs.py (one shared format), given as SPORT=PATH."""
    index = defaultdict(list)
    for spec in specs or []:
        sport, _, path = spec.partition("=")
        sport = sport.strip().lower()
        if sport not in bl.SPORTS or not path:
            raise ValueError(f"--history wants nba=PATH or nfl=PATH, not {spec!r}")
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
        for p in (doc.get("players") or {}).values():
            if p.get("name") and p.get("games"):
                index[(sport, _name_key(p["name"]))].append(p)
    return index


def pick_history(e, history) -> tuple[dict | None, str | None]:
    """Games of the pick's player that had finished before the pick was logged: (history, None) or
    (None, why it is unavailable). A game the player missed is not in the logs and never becomes a zero;
    a game without this stat is left out and counted."""
    if e["kind"] != "single" or e["market"] != "player_prop":
        return None, None
    if not history:
        return None, "No game-log file was supplied to this build."
    sel, g = e["selection"], e["game"]
    cutoff = _aware_dt(e.get("created_at"))
    if cutoff is None:
        return None, "The pick has no logged time, so no game can be shown as known before it."
    found = False
    for p in history.get((e["sport"], _name_key(sel["player"]))) or []:
        before = [x for x in p["games"] if x.get("participated", True)
                  and (_aware_dt(x.get("completed_at")) or cutoff) < cutoff]
        if not before:
            continue
        team = (before[-1].get("context") or {}).get("team")
        if team not in (g["away"], g["home"]):
            continue
        found = True
        rows, missing = [], 0
        for x in before:
            v = (x.get("stats") or {}).get(sel["stat"])
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                missing += 1
                continue
            ctx = x.get("context") or {}
            rows.append(dict(day=_game_day(x), season=x.get("season"), venue=ctx.get("venue"),
                             opp=ctx.get("opponent"), value=v))
        if not rows:
            return None, f"The game logs for {p['name']} have no {sel['stat'].replace('_', ' ')} before this pick."
        season = rows[-1]["season"]
        keep = [r for r in rows if r["season"] == season]
        keep = rows[-max(10, len(keep)):]                    # this season, and at least the last 10 games
        ev = before[-1].get("evidence") or {}
        return dict(player=p["name"], team=team, venue="home" if team == g["home"] else "away",
                    season=season, games=keep, missing_stat=missing, source=ev.get("ref"),
                    retrieved=ev.get("as_of"), cutoff=e["created_at"]), None
    return None, (f"No game log for {sel['player']} with a game finished before this pick was logged."
                  if not found else None)


# ---------------------------------------------------------------- dashboard rows

def _stat_label(stat) -> str:
    """Readable stat name with no digits, so a pick label never shows a number that could read as a line."""
    s = "three-pointers made" if stat == "threes" else STAT_NAMES.get(stat, str(stat).replace("_", " "))
    return s[:1].upper() + s[1:]


def _bet_label(e) -> tuple[str, str]:
    """Name and pick from the structured selection: side and market, never a line or a price."""
    sel, g, m = e["selection"], e["game"], e["market"]
    side = str(sel.get("side", "")).capitalize()
    if m == "player_prop":
        return sel["player"], f"{side} · {_stat_label(sel['stat'])}"
    if m == "total":
        return f"{g['away']} at {g['home']}", f"{side} · Game total"
    if m == "team_total":
        return sel["team"], f"{side} · Team total"
    return sel["team"], "Spread" if m == "spread" else "Moneyline"


_MARKET_NAMES = {"player_prop": "props", "spread": "spreads", "total": "totals", "moneyline": "moneylines",
                 "team_total": "team totals"}


def _score(actual):
    if isinstance(actual, str) and "-" in actual:
        try:
            a, h = (float(x) for x in actual.split("-", 1))
            return a, h
        except ValueError:
            return None
    return None


def _forecast_pair(e):
    """(stat key, forecast, actual) when both are numbers in the same units; actual zeros stay in."""
    proj = _num((e.get("projection") or {}).get("value"))
    actual = (e.get("settlement") or {}).get("actual")
    if proj is None or e.get("voided"):
        return None, proj, None
    m, sel, g, sport = e["market"], e["selection"], e["game"], e["sport"].upper()
    if m == "player_prop":
        return f"{sport}|{_stat_label(sel['stat'])}", proj, _num(actual)
    score = _score(actual)
    if m == "total":
        return f"{sport}|Game total", proj, (sum(score) if score else None)
    if m == "team_total":
        return f"{sport}|Team total", proj, (None if not score else score[0] if sel["team"] == g["away"] else score[1])
    margin = None if not score else (score[0] - score[1]) * (1 if sel["team"] == g["away"] else -1)
    return f"{sport}|Picked team's margin", proj, margin


def _local_path(text) -> bool:
    """A grade source that is a file on the grading machine says nothing to a reader and names a local folder."""
    return bool(re.match(r"^\s*(?:[A-Za-z]:[\\/]|/(?:tmp|home|Users|c)/)", str(text or "")))


def _bet_row(e, state, history) -> dict:
    r = result(e)
    row = dict(id=e["id"], kind=e["kind"], agent=agent_of(e), day=e["slate_date"],
               result="pending" if r == "open" else r, stance=e.get("stance"), status=e.get("status"),
               conditions=_conditions(e), reason=e.get("reason"), against=e.get("counterargument"),
               falsifier=e.get("falsifier"), correlation=e.get("correlation_note"), logged=e.get("created_at"),
               voided=(e.get("voided") or {}).get("reason"),
               factors=[dict(factor=f.get("factor"), kind=f.get("kind"), points=f.get("points"),
                             weight=f.get("weight"), n=f.get("n")) for f in e.get("factors") or []],
               sources=[dict(ref=x.get("ref"), as_of=x.get("as_of")) for x in e.get("evidence") or []
                        if isinstance(x, dict)],
               data_note=e.get("data_note"), unchecked=unchecked(e),
               reviews=[dict(at=x.get("at"), action=x.get("action"), reason=x.get("reason"))
                        for x in [*(e.get("reviews") or []),
                                  *([dict(e["reinstated"], action="reinstated")] if e.get("reinstated") else [])]])
    if e["kind"] == "parlay":
        legs = [state[i] for i in e["legs"] if i in state]
        games = {f"{x['game']['away']} at {x['game']['home']}" for x in legs}
        row.update(sports=sorted({x["sport"].upper() for x in legs}), name=f"{len(e['legs'])}-leg parlay",
                   pick=" · ".join(" ".join(_bet_label(x)).replace(" · ", " ") for x in legs),
                   game=games.pop() if len(games) == 1 else "Multiple games", market="Parlays",
                   legs=[dict(id=x["id"], name=_bet_label(x)[0], pick=_bet_label(x)[1],
                              game=f"{x['game']['away']} at {x['game']['home']}",
                              result=(lambda v: "pending" if v == "open" else v)(result(x))) for x in legs])
        return row
    sel, g, proj, s = e["selection"], e["game"], e.get("projection") or {}, e.get("settlement") or {}
    name, pick = _bet_label(e)
    key, forecast, actual = _forecast_pair(e)
    hist, missing = pick_history(e, history)
    row.update(sports=[e["sport"].upper()], name=name, pick=pick, game=f"{g['away']} at {g['home']}",
               market=f"{e['sport'].upper()} {_MARKET_NAMES[e['market']]}", prop=e["market"] == "player_prop",
               line=sel.get("line"), stat=_stat_label(sel["stat"]) if sel.get("stat") else None,
               fkey=key, forecast=forecast, method=proj.get("method"), actual=actual,
               actual_text=None if s.get("actual") is None else str(s["actual"]),
               result_source=None if _local_path(s.get("source")) else s.get("source"), history=hist, history_missing=missing)
    return row


def dashboard_data(state, runs=None, history=None) -> dict:
    """Everything the dashboard draws, as plain JSON. Every value comes from the ledger or the game logs
    supplied with --history. Entries without a Claude or GPT author are listed under issues, not drawn."""
    now = datetime.now(ET)
    rows = [_bet_row(e, state, history) for e in state.values() if agent_of(e)]
    return dict(generated=now.strftime("%b %d, %Y %I:%M %p ET").replace(" 0", " "), today=now.date().isoformat(),
                agents=[dict(key=a, name=NAMES[a]) for a in AGENTS], bets=rows,
                first_day=min((r["day"] for r in rows), default=None), issues=data_issues(state))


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


def dashboard_meta(state, attributed=()) -> dict:
    """Build revision and data cutoff, kept apart from the build time in dashboard_data()["generated"].
    `attributed` lists authors set in memory for this build with --attribute (the ledger is unchanged)."""
    return dict(revision=build_revision(), attributed=list(attributed),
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


def dashboard(state, runs=None, history=None, attributed=()) -> str:
    return render_dashboard(dashboard_data(state, runs, history), dashboard_meta(state, attributed))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", help="Ledger file (default $BET_LEDGER)")
    ap.add_argument("view", choices=("brief", "recap", "dashboard"))
    ap.add_argument("--date", help="Slate date (default: today ET for brief, yesterday ET for recap)")
    ap.add_argument("--out", required=True, help="Output folder (outside this public repo)")
    ap.add_argument("--history", action="append", default=[], metavar="SPORT=PATH",
                    help="dashboard: game logs from nba_game_logs.py / nfl_game_logs.py (nba=... or nfl=...); "
                         "only games finished before each pick was logged are shown; repeatable")
    ap.add_argument("--attribute", action="append", default=[], metavar="ID=AGENT",
                    help="Credit an entry with no recorded author to claude or gpt, in memory for this run only; "
                         "the ledger is not changed; repeatable")
    args = ap.parse_args(argv)
    state, out = load(args.ledger), Path(args.out)
    overrides = {}
    for item in args.attribute:
        eid, sep, agent = item.partition("=")
        if not sep or not eid:
            ap.error("--attribute wants ID=AGENT")
        if overrides.get(eid, agent) != agent:
            ap.error(f"--attribute names {eid} twice with different agents")
        overrides[eid] = agent
    attributed = apply_attribution(state, overrides)
    rp = bl.runs_path(bl.ledger_path(args.ledger))
    runs = bl.read_runs(bl.ledger_path(args.ledger)) if rp.exists() else None
    out.mkdir(parents=True, exist_ok=True)
    if args.view == "brief":
        day = args.date or today_et()
        (out / "brief.md").write_text(brief(state, day, runs), encoding="utf-8")
        svg = cushion_svg(state, sorted(singles(state, day), key=lambda e: (agent_of(e) or "", e["sport"])),
                          f"{day}: projection vs line, both agents")
        if svg:
            (out / "brief-chart.svg").write_text(svg, encoding="utf-8")
        print(json.dumps({a: len(singles(state, day, a)) for a in agents(state, day)} | {"date": day, "chart": bool(svg)}))
    elif args.view == "recap":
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
        page = dashboard(state, runs, load_history(args.history), attributed)
        (out / "dashboard.html").write_text(page, encoding="utf-8")
        print(json.dumps({"days": len({e['slate_date'] for e in state.values()}), "attributed": len(attributed),
                          "issues": len(data_issues(state))}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
