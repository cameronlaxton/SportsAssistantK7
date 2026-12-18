"""Prop Lab: how several player legs did together against chosen lines in past games.

Sport-agnostic (NBA and NFL). Reads the JSON the game-log builders write
(nba_reasoning_engine/nba_game_logs.py, nfl_prediction_engine/nfl_game_logs.py), joins the
players' games on (sport, season, game_id) and writes two files to --out:

    lab.json        the lab snapshot (lab_version 1): games, players, starting legs and the
                    reference results this module computed for them
    prop-lab.html   the page, from prop_lab_template.html beside this file; change lines,
                    lock legs and see which past games change outcome

    python shared/prop_lab.py build --logs _analysis_runtime/prop-lab/<folder>/logs.json \\
        --leg "Forward A:points:15+" --leg "Guard B:assists:o4.5" --leg "Forward C:points:10+" \\
        --out _analysis_runtime/prop-lab/<folder>

A line is N+ (at least N; never pushes), oX (over X; pushes at X) or uX (under X). 15+ equals
o14.5 for whole-number stats (a fractional value such as 14.8 minutes misses 15+ but clears
o14.5); o15 pushes at exactly 15.

Counts describe past games. They are not forecasts or probabilities, nothing is priced, and
individual hit rates are never multiplied together. A game a player did not play is left
out and listed, never counted as a zero; a played game with a 0 stays in. Prop Lab reads
game logs only: it has no access to the picks ledger and logs nothing. See PROP-LAB.md.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import subprocess
import sys

LAB_VERSION = 1
TEMPLATE = Path(__file__).resolve().with_name("prop_lab_template.html")
SLOT = "__LAB_DATA__"
MAX_LEGS = 6
STALE_HOURS = {"NBA": 36, "NFL": 8 * 24}
SOURCE_LABEL = {"NBA": "NBA game logs", "NFL": "nflverse play-by-play and schedule"}  # when games name no source
BUILDER = {"NBA": "nba_game_logs.py", "NFL": "nfl_game_logs.py"}
GAP_REASON = {"NBA": "dnp", "NFL": "unconfirmed"}
STAT_ORDER = {
    "NBA": ("points", "rebounds", "assists", "pra", "pr", "pa", "ra", "threes", "steals", "blocks",
            "stocks", "turnovers", "fgm", "fga", "fg3a", "ftm", "fta", "oreb", "dreb",
            "double_double", "triple_double", "plus_minus", "minutes"),
    "NFL": ("receptions", "receiving_yards", "targets", "rushing_yards", "rushing_attempts",
            "passing_yards", "passing_completions", "passing_attempts", "passing_tds",
            "interceptions", "receiving_tds", "rushing_tds", "anytime_tds")}
STAT_LABELS = {
    "points": ("Points", "PTS"), "rebounds": ("Rebounds", "REB"), "assists": ("Assists", "AST"),
    "threes": ("Threes made", "3PM"), "steals": ("Steals", "STL"), "blocks": ("Blocks", "BLK"),
    "turnovers": ("Turnovers", "TOV"), "pra": ("Pts + Reb + Ast", "PRA"), "pr": ("Pts + Reb", "PR"),
    "pa": ("Pts + Ast", "PA"), "ra": ("Reb + Ast", "RA"), "stocks": ("Steals + Blocks", "STL+BLK"),
    "fgm": ("Field goals made", "FGM"), "fga": ("Field goal attempts", "FGA"),
    "fg3a": ("Three attempts", "3PA"), "ftm": ("Free throws made", "FTM"),
    "fta": ("Free throw attempts", "FTA"), "oreb": ("Offensive rebounds", "OREB"),
    "dreb": ("Defensive rebounds", "DREB"), "double_double": ("Double-double", "DD"),
    "triple_double": ("Triple-double", "TD"), "plus_minus": ("Plus-minus", "+/-"),
    "minutes": ("Minutes", "MIN"), "receptions": ("Receptions", "REC"),
    "receiving_yards": ("Receiving yards", "REC YDS"), "rushing_yards": ("Rushing yards", "RUSH YDS"),
    "passing_yards": ("Passing yards", "PASS YDS"), "targets": ("Targets", "TGT")}
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


class SnapshotError(ValueError):
    """The inputs cannot make an honest snapshot (duplicate game, mixed sports ...)."""


# --------------------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------------------

def _number(value) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def _num(value):
    """Whole floats as ints, so the snapshot reads 15 rather than 15.0."""
    return int(value) if _number(value) and float(value).is_integer() else value


def _aware(text: str) -> datetime:
    dt = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _eastern(dt: datetime) -> datetime:
    """US Eastern wall time (DST from the second Sunday of March to the first Sunday of November)."""
    utc = dt.astimezone(timezone.utc).replace(tzinfo=None)

    def nth_sunday(year, month, n):
        first = date(year, month, 1)
        return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))
    d = utc.date()
    dst = nth_sunday(d.year, 3, 2) <= d < nth_sunday(d.year, 11, 1)
    return utc + timedelta(hours=-4 if dst else -5)


def game_date(completed_at: str) -> str:
    """The ET game date. Builders stamp completion a few hours after tip-off or kickoff, so
    stepping back six hours from ET lands on the day the game was played."""
    return (_eastern(_aware(completed_at)) - timedelta(hours=6)).date().isoformat()


def stat_label(stat: str) -> dict:
    label, short = STAT_LABELS.get(stat) or (stat.replace("_", " ").capitalize(),) * 2
    return dict(label=label, short=short)


def alt_step(stat: str) -> int:
    """Spacing of the alternate lines: wider for yards and big point totals."""
    return 5 if stat.endswith("_yards") else 2 if stat in ("points", "pra", "pr", "pa") else 1


def parse_line(text: str) -> dict:
    """'15+' -> at least 15; 'o14.5' / 'over 14.5' -> over; 'u5.5' / 'under 5.5' -> under."""
    t = str(text).strip().lower().replace(" ", "")
    kind = "at_least" if t.endswith("+") else "over" if t.startswith("o") else "under" if t.startswith("u") else None
    raw = t[:-1] if kind == "at_least" else t.lstrip("overundr") if kind else t
    try:
        value = float(raw)
    except ValueError:
        value = None
    if kind is None or value is None or not math.isfinite(value) or value < 0:
        raise ValueError(f"line {text!r}: use N+ (at least N), oX (over X) or uX (under X)")
    if kind == "at_least" and not value.is_integer():
        raise ValueError(f"line {text!r}: N+ needs a whole number; use oX for a half-point over")
    if not (value * 2).is_integer():
        raise ValueError(f"line {text!r}: lines move in steps of 0.5")
    return dict(type=kind, value=_num(value))


def line_text(leg: dict) -> str:
    v = leg["value"]
    return f"{v:g}+" if leg["type"] == "at_least" else f"{'Over' if leg['type'] == 'over' else 'Under'} {v:g}"


def outcome(value, leg) -> str | None:
    """hit / push / miss for one game; None when the stat was not recorded."""
    if value is None:
        return None
    x = leg["value"]
    if leg["type"] == "at_least":
        return "hit" if value >= x else "miss"
    if leg["type"] == "over":
        return "hit" if value > x else "push" if value == x else "miss"
    return "hit" if value < x else "push" if value == x else "miss"


# --------------------------------------------------------------------------------------
# Snapshot
# --------------------------------------------------------------------------------------

def _sport(doc: dict, index: int, sport: str | None) -> str:
    found = doc.get("sport")
    if not found:
        seasons = doc.get("seasons") or []
        # nfl_game_logs.py writes no sport field; its seasons are years.
        found = "NFL" if seasons and all(isinstance(s, int) and not isinstance(s, bool) for s in seasons) else sport
    if not found:
        raise SnapshotError(f"input {index + 1}: cannot tell the sport; pass --sport NBA or --sport NFL")
    found = str(found).upper()
    if found not in STALE_HOURS:
        raise SnapshotError(f"input {index + 1}: sport {found!r} is not NBA or NFL")
    return found


def _season_of_gap(gap_date: str, records: list[dict]):
    """Builder gaps carry no season: take it from the player's latest record on or before the gap
    (gaps lie inside a team stint that began with a logged game), else the earliest record."""
    before = [r for r in records if r["date"] <= gap_date]
    pick = max(before, key=lambda r: r["date"]) if before else min(records, key=lambda r: r["date"], default=None)
    return None if pick is None else pick["season"]


def _matchup(team, opp, venue):
    if not opp:
        return team or ""
    if venue == "home":
        return f"{opp} at {team}"
    if venue == "away":
        return f"{team} at {opp}"
    return f"{min(team, opp)} v {max(team, opp)}" + (" (neutral)" if venue == "neutral" else "")


def load_players(docs: list[dict], *, sport: str | None = None, seasons=None):
    """Normalise builder outputs into (sport, players, unresolved, games, inputs, filtered)."""
    if not docs:
        raise SnapshotError("no game-log inputs")
    sports = {_sport(doc, i, sport) for i, doc in enumerate(docs)}
    if len(sports) != 1:
        raise SnapshotError(f"inputs mix sports ({', '.join(sorted(sports))}); build one lab per sport")
    sport = sports.pop()
    wanted = None if not seasons else {str(s) for s in seasons}
    players, unresolved, games, inputs, filtered = {}, {}, {}, [], 0
    for doc in docs:
        # The builders name the feed at the start of each game's evidence ref, e.g. "nba_api league
        # game logs (files) written by ..." or "ESPN player box scores via ... (files) ...".
        feeds = sorted({str((g.get("evidence") or {}).get("ref") or "").split(" (", 1)[0].strip()
                        for e in (doc.get("players") or {}).values() for g in e.get("games") or []} - {""})
        inputs.append(dict(builder=BUILDER[sport], feeds=feeds, tool_version=doc.get("tool_version"),
                           generated_at=doc.get("generated_at"), seasons=doc.get("seasons") or [],
                           sources=[dict(label=str(s.get("path") or "").replace("\\", "/").rsplit("/", 1)[-1],
                                         retrieved_at=s.get("retrieved_at")) for s in doc.get("sources") or []]))
        for selector, entry in (doc.get("players") or {}).items():
            ids = entry.get("ids") or []
            if len(ids) != 1:
                unresolved[selector] = list(entry.get("warnings") or ["no unique player for this selector"])
                continue
            key = f"{sport}:{ids[0]}"
            name = entry.get("name") or selector
            if key in players:
                raise SnapshotError(f"{name} appears in two inputs; build each player once")
            records, seen, every = [], set(), []
            for g in entry.get("games") or []:
                season = g["season"]
                every.append(dict(date=game_date(g["completed_at"]), season=season))
                if wanted is not None and str(season) not in wanted:
                    filtered += 1
                    continue
                gkey = f"{sport}:{season}:{g['game_id']}"
                if gkey in seen:
                    raise SnapshotError(f"{name} has game {g['game_id']} ({season}) twice; the snapshot is "
                                        "refused rather than de-duplicated")
                seen.add(gkey)
                ctx = g.get("context") or {}
                team, opp, venue = ctx.get("team") or g.get("role"), ctx.get("opponent"), ctx.get("venue")
                stats = {k: _num(v) for k, v in (g.get("stats") or {}).items() if v is None or _number(v)}
                record = dict(g=gkey, season=season, date=game_date(g["completed_at"]),
                              completed_at=g["completed_at"], team=team, opp=opp, venue=venue,
                              played=bool(g.get("participated", True)), stats=stats)
                records.append(record)
                info = games.setdefault(gkey, dict(season=season, game_id=str(g["game_id"]), date=record["date"],
                                                   matchup=_matchup(team, opp, venue)))
                if venue in ("home", "away") and " at " not in info["matchup"]:
                    info["matchup"] = _matchup(team, opp, venue)
            gaps = []
            for gap in entry.get("gaps") or []:
                # Infer from every logged game, not only those the season filter kept, so a gap from a
                # left-out season is not pulled into a kept one.
                season = _season_of_gap(gap["date"], every) if every else None
                if season is None or (wanted is not None and str(season) not in wanted):
                    filtered += season is not None
                    continue
                gkey = f"{sport}:{season}:{gap['game_id']}"
                if gkey in seen:
                    played = next(r["played"] for r in records if r["g"] == gkey)
                    if played:
                        raise SnapshotError(f"{name}: game {gap['game_id']} is listed as played and as a gap")
                    continue  # a no-minutes row: the record already says so
                seen.add(gkey)
                gaps.append(dict(g=gkey, date=gap["date"], team=gap.get("team"), reason=GAP_REASON[sport]))
                games.setdefault(gkey, dict(season=season, game_id=str(gap["game_id"]), date=gap["date"],
                                            matchup=_matchup(gap.get("team"), gap.get("opponent"), None)))
            records.sort(key=lambda r: (r["date"], r["g"]))
            gaps.sort(key=lambda r: (r["date"], r["g"]))
            latest = [r for r in records if r["played"]] or records
            players[key] = dict(key=key, selector=selector, name=name, ids=ids, input=len(inputs) - 1,
                                team=latest[-1]["team"] if latest else None,
                                games=records, gaps=gaps, warnings=list(entry.get("warnings") or []))
    return sport, players, unresolved, games, inputs, filtered


def _find(players: dict, unresolved: dict, query: str) -> str:
    q = str(query).strip().lower()
    for key, p in players.items():
        if q in (key.lower(), str(p["ids"][0]).lower(), p["selector"].lower(), p["name"].lower()):
            return key
    hits = [k for k, p in players.items() if q in p["name"].lower() or q in p["selector"].lower()]
    if len(hits) == 1:
        return hits[0]
    for selector, warnings in unresolved.items():
        if q in selector.lower():
            raise SnapshotError(f"player {query!r}: the builder could not resolve {selector!r}: {'; '.join(warnings)}")
    names = ", ".join(players[k]["name"] for k in hits) or "none"
    raise SnapshotError(f"player {query!r} matches {names} in the inputs; use a fuller name or the player id")


def _stats_of(player: dict) -> set:
    return {k for r in player["games"] for k, v in r["stats"].items() if v is not None}


def build_snapshot(docs: list[dict], legs: list[dict], *, sport=None, seasons=None, title=None, now=None) -> dict:
    """legs: [{player: query, stat, type, value}] (type/value as parse_line returns)."""
    if not 1 <= len(legs) <= MAX_LEGS:
        raise SnapshotError(f"a lab takes 1 to {MAX_LEGS} legs")
    sport, players, unresolved, games, inputs, filtered = load_players(docs, sport=sport, seasons=seasons)
    resolved = []
    for leg in legs:
        key = _find(players, unresolved, leg["player"])
        available = _stats_of(players[key])
        if leg["stat"] not in available:
            raise SnapshotError(f"{players[key]['name']} has no {leg['stat']!r} values; available: "
                                f"{', '.join(sorted(available)) or 'none'}")
        resolved.append(dict(player=key, stat=leg["stat"], type=leg["type"], value=_num(leg["value"])))
    included = sorted({r["season"] for p in players.values() for r in p["games"]}, key=str)
    if seasons and not included:
        raise SnapshotError(f"no games in season(s) {', '.join(map(str, seasons))}")
    # A player with no stat values (for example, no games left after the season filter) cannot be a
    # leg, so they are left out of the snapshot rather than offered on the page.
    legged = {leg["player"] for leg in resolved}
    dropped = sorted(p["name"] for k, p in players.items() if k not in legged and not _stats_of(p))
    players = {k: p for k, p in players.items() if k in legged or _stats_of(p)}
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    # Each input is as fresh as its newest source (as the builders stamp it), and the lab is only as
    # fresh as its oldest contributing input, so one fresh batch cannot hide a stale one.
    for item in inputs:
        stamps = []
        for s in item["sources"]:
            try:
                stamps.append(_aware(s["retrieved_at"]))
            except (TypeError, ValueError):
                pass
        item["retrieved_at"] = max(stamps).isoformat(timespec="seconds") if stamps else None
    used = [inputs[i] for i in sorted({p["input"] for p in players.values()})]
    known = [_aware(i["retrieved_at"]) for i in used if i["retrieved_at"]]
    unknown = len(used) - len(known)
    retrieved = min(known) if known else None
    age = None if retrieved is None else round((now - retrieved).total_seconds() / 3600, 1)
    played = [r for p in players.values() for r in p["games"] if r["played"]]
    catalog = set().union(*(_stats_of(p) for p in players.values())) if players else set()
    order = STAT_ORDER[sport]
    stats = sorted(catalog, key=lambda s: (order.index(s) if s in order else len(order), s))
    years = {g["date"][:4] for g in games.values()}
    for info in games.values():
        y, m, d = info["date"].split("-")
        info["label"] = f"{MONTHS[int(m) - 1]} {int(d)}" + (f" '{y[2:]}" if len(years) > 1 else "")
    for p in players.values():
        for r in p["games"]:
            del r["completed_at"], r["season"]
    snapshot = dict(
        lab_version=LAB_VERSION, sport=sport, title=title or None,
        built_at=now.isoformat(timespec="seconds").replace("+00:00", "Z"),
        source_label="; ".join(dict.fromkeys(f for i in inputs for f in i["feeds"])) or SOURCE_LABEL[sport],
        inputs=inputs,
        freshness=dict(retrieved_at=None if retrieved is None else retrieved.isoformat(timespec="seconds"),
                       completed_through=max((r["date"] for r in played), default=None),
                       age_hours=age, threshold_hours=STALE_HOURS[sport], inputs=len(used), unknown_inputs=unknown,
                       status="current" if age is not None and not unknown and age <= STALE_HOURS[sport] else "stale"),
        filters=dict(seasons=included, left_out=filtered, players_left_out=dropped),
        stats={s: dict(**stat_label(s), step=alt_step(s)) for s in stats},
        games=dict(sorted(games.items(), key=lambda kv: (kv[1]["date"], kv[0]))),
        players=[{k: v for k, v in p.items() if k not in ("selector", "input")} for p in players.values()],
        legs=resolved)
    snapshot["reference"] = Lab(snapshot).reference(resolved)
    return snapshot


# --------------------------------------------------------------------------------------
# Calculations (the page repeats these in JavaScript and checks itself against reference)
# --------------------------------------------------------------------------------------

class Lab:
    def __init__(self, snapshot: dict):
        self.games = snapshot["games"]
        self.stats = snapshot["stats"]
        self.players = {p["key"]: p for p in snapshot["players"]}
        self.rec = {k: {r["g"]: r for r in p["games"]} for k, p in self.players.items()}
        self.played = {k: sorted((r["g"] for r in p["games"] if r["played"]), key=self.order)
                       for k, p in self.players.items()}

    def order(self, g):
        return (self.games[g]["date"], g)

    def value(self, leg, g):
        r = self.rec[leg["player"]].get(g)
        return None if r is None else r["stats"].get(leg["stat"])

    def sample(self, legs):
        """Shared games (every leg's player played), the scorable ones (every leg's stat recorded),
        and what was left out and why. Lines never change any of it."""
        pks = list(dict.fromkeys(l["player"] for l in legs))
        sets = [set(self.played[pk]) for pk in pks]
        shared = sorted(set.intersection(*sets), key=self.order)
        scorable, missing = [], []
        for g in shared:
            gone = [i for i, l in enumerate(legs) if self.value(l, g) is None]
            (missing.append(dict(g=g, legs=gone)) if gone else scorable.append(g))
        excluded = []
        for k, pk in enumerate(pks):
            others = [s for j, s in enumerate(sets) if j != k]
            out = [(gap["g"], gap["reason"]) for gap in self.players[pk]["gaps"]]
            out += [(r["g"], "no_minutes") for r in self.players[pk]["games"] if not r["played"]]
            excluded += [dict(g=g, player=pk, reason=why) for g, why in out if all(g in s for s in others)]
        excluded.sort(key=lambda x: (self.order(x["g"]), x["player"]))
        accounted = set(shared) | {x["g"] for x in excluded}
        other = len({g for s in sets for g in s} - accounted)
        return dict(shared=shared, scorable=scorable, missing=missing, excluded=excluded, other=other)

    def evaluate(self, legs, g):
        values = [self.value(l, g) for l in legs]
        outs = [outcome(v, l) for v, l in zip(values, legs)]
        missed = [i for i, o in enumerate(outs) if o == "miss"]
        result = "missed" if missed else "push" if "push" in outs else "cleared"
        return dict(values=values, outcomes=outs, missed=missed, result=result)

    @staticmethod
    def window(scorable, size=None):
        return list(scorable) if size is None else list(scorable[-size:]) if size > 0 else []

    def tiles(self, legs, ids):
        ev = [self.evaluate(legs, g) for g in ids]
        return dict(n=len(ids), cleared=sum(e["result"] == "cleared" for e in ev),
                    one=sum(len(e["missed"]) == 1 for e in ev), two_plus=sum(len(e["missed"]) > 1 for e in ev),
                    push=sum(e["result"] == "push" for e in ev))

    def own(self, leg):
        """The leg alone over all the player's played games (it ignores the other legs and the window)."""
        p, out = self.players[leg["player"]], dict(hit=0, push=0, n=0, missing=0)
        for g in self.played[leg["player"]]:
            o = outcome(self.value(leg, g), leg)
            if o is None:
                out["missing"] += 1
                continue
            out["n"] += 1
            out["hit"] += o == "hit"
            out["push"] += o == "push"
        out["dnp"] = len(p["gaps"])
        out["no_minutes"] = sum(not r["played"] for r in p["games"])
        return out

    def levels(self, leg):
        step, v = self.stats[leg["stat"]]["step"], leg["value"]
        lo = 0 if leg["type"] == "at_least" else v - math.floor(v)
        start = v - step * min(2, math.floor((v - lo) / step))
        return [_num(start + i * step) for i in range(5)]

    def easier(self, leg):
        """One alternate-line step easier, or None when the line cannot get easier."""
        step, v = self.stats[leg["stat"]]["step"], leg["value"]
        if leg["type"] == "under":
            return _num(v + step)
        lo = 0 if leg["type"] == "at_least" else v - math.floor(v)
        return None if v - step < lo else _num(v - step)

    def alternates(self, legs, j, ids):
        rows = []
        for v in self.levels(legs[j]):
            alt = dict(legs[j], value=v)
            trial = [alt if i == j else l for i, l in enumerate(legs)]
            rows.append(dict(value=v, all=sum(self.evaluate(trial, g)["result"] == "cleared" for g in ids),
                             alone=sum(outcome(self.value(alt, g), alt) == "hit" for g in ids)))
        return rows

    def compare(self, before, after, ids):
        """Games whose combined result changed between two leg states over the same games."""
        a = [self.evaluate(before, g)["result"] for g in ids]
        b = [self.evaluate(after, g)["result"] for g in ids]

        def pick(test):
            return [g for g, x, y in zip(ids, a, b) if test(x, y)]
        return dict(gained=pick(lambda x, y: y == "cleared" != x), lost=pick(lambda x, y: x == "cleared" != y),
                    to_push=pick(lambda x, y: (x, y) == ("missed", "push")),
                    from_push=pick(lambda x, y: (x, y) == ("push", "missed")),
                    before=a.count("cleared"), after=b.count("cleared"))

    def blockers(self, legs, ids):
        """Games missed on exactly one leg, by leg index."""
        out = {}
        for g in ids:
            missed = self.evaluate(legs, g)["missed"]
            if len(missed) == 1:
                out.setdefault(missed[0], []).append(g)
        return out

    @staticmethod
    def describe(values):
        known = sorted(v for v in values if v is not None)
        if not known:
            return dict(mean=None, median=None)
        n = len(known)
        return dict(mean=sum(v for v in values if v is not None) / n,
                    median=(known[(n - 1) // 2] + known[n // 2]) / 2)

    def reference(self, legs):
        """What the page must reproduce for the starting legs before it shows any number."""
        s = self.sample(legs)
        ids = s["scorable"]
        return dict(
            shared=len(s["shared"]), scorable=ids, missing=s["missing"], excluded=s["excluded"], other=s["other"],
            results={g: self.evaluate(legs, g)["result"] for g in ids},
            tiles={str(size or "all"): self.tiles(legs, self.window(ids, size)) for size in (None, 10, 5)},
            legs=[dict(shared=dict(hit=sum(outcome(self.value(l, g), l) == "hit" for g in ids),
                                   push=sum(outcome(self.value(l, g), l) == "push" for g in ids)),
                       own=self.own(l), easier=self.easier(l),
                       alternates=self.alternates(legs, j, ids),
                       **self.describe([self.value(l, g) for g in ids]))
                  for j, l in enumerate(legs)])


# --------------------------------------------------------------------------------------
# Page and command line
# --------------------------------------------------------------------------------------

def _embed(obj) -> str:
    """JSON that can sit inside <script type="application/json">: no '<' survives, so nothing closes the tag."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def render_page(snapshot: dict) -> str:
    try:
        page = TEMPLATE.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError(f"Prop Lab template missing: {TEMPLATE.name} must ship beside "
                                f"{Path(__file__).name}") from None
    block = f'<script id="lab-data" type="application/json">{SLOT}</script>'
    if page.count(SLOT) != 1 or block not in page:
        raise ValueError(f"{TEMPLATE.name} must hold {SLOT} exactly once, in its lab-data JSON block")
    return page.replace(SLOT, _embed(snapshot))


OUTPUT_FILES = ("lab.json", "prop-lab.html")
# Inherited variables that would point git at another repository, or stop it finding this one.
_GIT_LOCATION_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                      "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_CEILING_DIRECTORIES",
                      "GIT_DISCOVERY_ACROSS_FILESYSTEM")


def git_env() -> dict:
    """The environment without repository-location overrides, so `git -C DIR` checks DIR's repository."""
    return {k: v for k, v in os.environ.items() if k.upper() not in _GIT_LOCATION_VARS}


def check_output_dir(out: Path) -> None:
    """Refuse to write inside a Git working tree unless Git ignores every file the lab writes there."""
    out = out.resolve()
    for parent in (out, *out.parents):
        if (parent / ".git").exists():
            # One check per file: `check-ignore -q` takes a single path, and without -q a call with
            # several paths succeeds if any one of them is ignored.
            try:
                ignored = all(subprocess.run(["git", "-C", str(parent), "check-ignore", "-q", "--no-index",
                                              (out / name).relative_to(parent).as_posix()],
                                             capture_output=True, env=git_env()).returncode == 0
                              for name in OUTPUT_FILES)
            except OSError:
                ignored = False
            if not ignored:
                raise SnapshotError(f"refusing to write into {out}: it is inside the Git working tree {parent} "
                                    "and not ignored; use _analysis_runtime/prop-lab/<folder>")
            return


def _leg_arg(text: str) -> dict:
    parts = text.rsplit(":", 2)
    if len(parts) != 3 or not all(p.strip() for p in parts):
        raise argparse.ArgumentTypeError(f"--leg expects PLAYER:STAT:LINE, got {text!r}")
    try:
        line = parse_line(parts[2])
    except ValueError as err:
        raise argparse.ArgumentTypeError(str(err)) from None
    return dict(player=parts[0].strip(), stat=parts[1].strip(), **line)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="Write lab.json and prop-lab.html")
    b.add_argument("--logs", type=Path, action="append", required=True,
                   help="Output of nba_game_logs.py or nfl_game_logs.py; repeatable (one sport)")
    b.add_argument("--leg", type=_leg_arg, action="append", required=True, metavar="PLAYER:STAT:LINE",
                   help="e.g. 'Forward A:points:15+', 'Guard B:assists:o4.5'; repeatable, up to 6")
    b.add_argument("--season", action="append", help="Keep only this season (2026-27 or 2026); repeatable")
    b.add_argument("--sport", choices=("NBA", "NFL"), help="Only when an input does not say")
    b.add_argument("--title", help="Line under the page title, e.g. the matchup")
    b.add_argument("--out", type=Path, required=True, help="Folder for lab.json and prop-lab.html")
    args = ap.parse_args(argv)
    try:
        check_output_dir(args.out)
        docs = [json.loads(p.read_text(encoding="utf-8-sig")) for p in args.logs]
        snapshot = build_snapshot(docs, args.leg, sport=args.sport, seasons=args.season, title=args.title)
        page = render_page(snapshot)
    except (SnapshotError, OSError, ValueError, KeyError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "lab.json").write_text(json.dumps(snapshot, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (args.out / "prop-lab.html").write_text(page, encoding="utf-8")
    ref, names = snapshot["reference"], {p["key"]: p["name"] for p in snapshot["players"]}
    t = ref["tiles"]["all"]
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    print(f"{snapshot['sport']} lab, {len(snapshot['players'])} players, data {snapshot['freshness']['status']} "
          f"(completed through {snapshot['freshness']['completed_through']})")
    for leg, r in zip(snapshot["legs"], ref["legs"]):
        print(f"  {names[leg['player']]} {line_text(leg)} {leg['stat']}: own games {r['own']['hit']} of {r['own']['n']}")
    print(f"  shared games {ref['shared']}, scorable {t['n']}: cleared all {t['cleared']}, missed one {t['one']}, "
          f"missed two or more {t['two_plus']}, push {t['push']}")
    print(f"wrote {args.out / 'lab.json'} and {args.out / 'prop-lab.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
