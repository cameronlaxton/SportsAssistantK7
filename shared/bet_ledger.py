"""bet_ledger.py: the suggestion ledger for NBA and NFL (props, game bets, parlays).

Every suggestion the assistant makes is logged here and graded after the game as a SHADOW
evaluation: the record exists to learn which kinds of calls hold up, never to size stakes.
The ledger is an append-only JSON Lines file of events; the current state of an entry is the
fold of its events, so nothing is overwritten and every change keeps its time and source.

    suggest   a new entry (single or parlay), with line, side, price if seen, stance, context
    close     the closing line and closing prices of both sides, with source and time
    settle    the result: an actual stat (props) or a final score (game bets), or void
    void      an entry withdrawn before the game, or whose stated condition failed (with the reason)
    annotate  structured factors / projection added to an entry before its result

Every entry is graded on whether its side hit, priced or not (watchlist entries included): hit
rate is the primary measure. Each single carries structured `factors` (kind, toward/against
the pick, weight, sample size when known) and a numeric `projection` with its method when an
agent is set (optional for unattributed singles). Parlays use already-logged singles as legs.
The report can break results down by the reasoning used, not only by market.

Commands (sport-agnostic; run from anywhere; --ledger PATH goes before the command):

    python bet_ledger.py [--ledger PATH] add slate.json
    # --odds is the closing price of the side we picked, --other-odds the opposite side's
    python bet_ledger.py close --entry ID --line 24.5 --odds -115 --other-odds -105 \\
        --book DK --seen-at 2026-12-16T23:55:00-05:00 --source "DK app"
    python bet_ledger.py settle --logs nba_logs.json [--logs nfl_logs.json]   # props + scores
    python bet_ledger.py settle --stat ID=27 --score "2026-12-16:BOS@IND=112-108" --dnp ID \\
        --source "nba.com box score" --source-at 2026-12-17T01:30:00-05:00
    python bet_ledger.py report [--markdown out.md] [--since 2026-12-01]
    python bet_ledger.py list [--open]

Default ledger path: $BET_LEDGER, else ledger_data/ledger.jsonl at the repository root
(git-ignored: picks never go in the public repository). Managed private ledger writes commit and push.

Grading rules:
  * Props: over/under at the line against the actual stat; equal is a push. A game the player
    did not play (a builder `gap` or participated=false) voids the prop. Missing data never
    becomes zero: an entry with no result stays open.
  * A pick its agent withdrew before tip, or whose own stated condition failed, is void whether
    its side hit or missed: nobody should have placed it. The settlement, if any, stays in the
    file, so the hidden result can still be read. `requires` states a condition the grader can
    check itself (a named player plays or is out); settle_ledger.py voids the entry when it
    fails. A condition nobody can show to have failed leaves the pick graded.
  * Spread: team margin + line (>0 win, 0 push). Total: points vs line. Moneyline: margin > 0
    wins, a tie pushes. Team total: team points vs line.
  * Parlays are graded only from their legs: any losing leg loses; void and push legs drop out
    and the price is recomputed from the remaining legs; all legs void/push is a push.
    Parlays are reported separately from singles.
  * Flat 1-unit shadow profit is bookkeeping for comparing call types, not a stake size.
    It needs a price; unpriced (watchlist) entries are graded win/loss only.

Closing-line value (shadow grading only; never shown in picks):
  * Line CLV: points gained against the closing line in the bet's favour.
  * Price CLV: only when the closing line equals the taken line and both closing prices are
    known: the power-devigged closing probability of our side minus the raw implied
    probability of the price taken. This devig math lives here and nowhere in the pick flow.
"""
from __future__ import annotations

import argparse
import subprocess
from ledger_io import SyncError, managed, replace_bytes, transaction
import hashlib
import math
import json
import os
import statistics
import sys
import unicodedata
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

try:
    from sports_sim import american_to_decimal, american_to_prob, devig
except ImportError:
    from sim_toolkit import american_to_decimal, american_to_prob, devig  # type: ignore

LEDGER_VERSION = "2.0.0"
AGENTS = ("claude", "gpt")
PREFERRED_ODDS = -250      # preferred, never required: PROP-RESEARCH.md, "Price preference"
PARLAY_LEG_ODDS = -500     # at this price or steeper a pick is meant as a parlay leg, not a single
REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LEDGER = REPO_ROOT / "ledger_data" / "ledger.jsonl"

SPORTS = ("nba", "nfl")
GAME_MARKETS = ("spread", "total", "moneyline", "team_total")
MARKETS = ("player_prop",) + GAME_MARKETS
STANCES = ("strong", "solid", "lean", "watch", "pass")
STATUSES = ("suggested", "conditional", "watchlist")
SIDES = {"player_prop": ("over", "under"), "total": ("over", "under"),
         "team_total": ("over", "under"), "spread": ("team",), "moneyline": ("team",)}
RESULTS = ("win", "loss", "push", "void")
VOID_KINDS = ("withdrawn", "failed_condition")
REQUIRE_STATUSES = ("plays", "out")
# Structured reasons: what each call leaned on, so results can later be broken down by factor
# (calibrating context and interpretation, not only hit rate).
FACTOR_KINDS = ("recent_form", "season_form", "situational_split", "matchup", "role_usage",
                "minutes_volume", "injury_availability", "game_script", "pace", "rest_schedule",
                "weather", "scheme", "line_movement", "other")
FACTOR_POINTS = ("toward", "against", "neutral")     # relative to the side picked
FACTOR_WEIGHTS = ("primary", "secondary", "minor")


class LedgerError(ValueError):
    """Invalid entry or event; never silently accepted."""


# ---------------------------------------------------------------- time and identity

def _aware(value, name) -> str:
    if not value:
        raise LedgerError(f"{name} is required (ISO time with a timezone)")
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError as err:
        raise LedgerError(f"{name}: {err}") from None
    if dt.tzinfo is None:
        raise LedgerError(f"{name} needs a timezone: {value!r}")
    return dt.isoformat()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def game_key(entry_or_game) -> str:
    g = entry_or_game.get("game", entry_or_game)
    return f"{g['date']}:{g['away']}@{g['home']}"


def entry_id(entry: dict) -> str:
    sel = entry.get("selection", {})
    if entry["kind"] == "parlay":
        basis = "|".join(sorted(leg if isinstance(leg, str) else entry_id(leg) for leg in entry["legs"]))
        body = f"parlay|{basis}"
    else:
        body = "|".join(str(x) for x in (entry["sport"], game_key(entry), entry["market"],
                                         sel.get("player", ""), sel.get("stat", ""),
                                         sel.get("team", ""), sel.get("side", ""), _line_key(sel.get("line"))))
    agent = entry.get("agent")
    if agent:
        if agent not in AGENTS:
            raise LedgerError("agent must be claude or gpt")
        digest = hashlib.sha256(body.lower().encode()).hexdigest()[:24]
        return f"{agent}-{entry['kind']}-{digest}"
    digest = hashlib.sha1(body.lower().encode()).hexdigest()[:8]
    prefix = entry.get("sport", "multi") if entry["kind"] == "single" else "parlay"
    return f"{prefix}-{entry.get('slate_date', entry.get('game', {}).get('date', 'x'))}-{digest}"


# ---------------------------------------------------------------- validation

def _num(value, name) -> float:
    """A finite real number (not a bool); rejects NaN and infinities."""
    if isinstance(value, bool):
        raise LedgerError(f"{name} must be a number, not {value!r}")
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise LedgerError(f"{name} must be a number: {value!r}") from None
    if not math.isfinite(x):
        raise LedgerError(f"{name} must be finite: {value!r}")
    return x


def _finite(value) -> bool:
    """True for a finite real number that is not a bool (builder-log values are checked, not trusted)."""
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def _line_key(value) -> str:
    """Lossless canonical text for a numeric line: 20 == 20.0 and -0.0 == 0.0, 20.00001 != 20.00002."""
    return "" if value in (None, "") else repr(float(value) + 0.0)


def outside_preferred_odds(entry) -> bool:
    """True when the price taken is steeper than PREFERRED_ODDS. It flags a pick and never blocks one."""
    odds = (entry.get("price") or {}).get("odds")
    return odds is not None and odds < PREFERRED_ODDS


def _odds(value, name):
    if value is None:
        return None
    try:
        american_to_prob(value)
    except Exception as err:  # noqa: BLE001 - re-raised with context
        raise LedgerError(f"{name}: {err}") from None
    return value


def validate_single(entry: dict) -> dict:
    e = dict(entry)
    e["kind"] = "single"
    if e.get("sport") not in SPORTS:
        raise LedgerError(f"sport must be one of {SPORTS}: {e.get('sport')!r}")
    if e.get("market") not in MARKETS:
        raise LedgerError(f"market must be one of {MARKETS}: {e.get('market')!r}")
    g = e.get("game") or {}
    for k in ("date", "away", "home"):
        if not g.get(k):
            raise LedgerError(f"game.{k} is required")
    date.fromisoformat(g["date"])
    e["slate_date"] = e.get("slate_date") or g["date"]
    sel = dict(e.get("selection") or {})
    market = e["market"]
    if sel.get("side") not in SIDES[market]:
        raise LedgerError(f"{market} side must be one of {SIDES[market]}: {sel.get('side')!r}")
    if market == "player_prop":
        if not sel.get("player") or not sel.get("stat"):
            raise LedgerError("player_prop needs selection.player and selection.stat")
    if market in ("spread", "moneyline", "team_total"):
        if sel.get("team") not in (g["away"], g["home"]):
            raise LedgerError(f"selection.team must be {g['away']} or {g['home']}: {sel.get('team')!r}")
    if market == "moneyline":
        sel["line"] = None
    else:
        if not isinstance(sel.get("line"), (int, float)):
            raise LedgerError(f"{market} needs a numeric selection.line")
        sel["line"] = _num(sel["line"], "selection.line")
    e["selection"] = sel
    price = e.get("price")
    if price:
        price = dict(price)
        _odds(price.get("odds"), "price.odds")
        _odds(price.get("other_side_odds"), "price.other_side_odds")
        if price.get("odds") is not None:
            price["seen_at"] = _aware(price.get("seen_at"), "price.seen_at")
            if not price.get("book"):
                raise LedgerError("price.book is required with price.odds")
        e["price"] = price
    status = e.get("status") or ("conditional" if e.get("conditions") else
                                  "suggested" if price and price.get("odds") is not None else "watchlist")
    if e.get("conditions") and status != "conditional":
        raise LedgerError("an entry with conditions must have status conditional (unresolved availability)")
    if status not in STATUSES:
        raise LedgerError(f"status must be one of {STATUSES}")
    if status == "suggested" and not (price and price.get("odds") is not None):
        raise LedgerError("a suggested entry needs a price; use status watchlist without one")
    if status == "conditional" and not e.get("conditions"):
        raise LedgerError("a conditional entry needs its conditions")
    e["status"] = status
    if e.get("requires"):
        if not e.get("conditions"):
            raise LedgerError("requires restates a condition for the grader; put the wording in conditions too")
        e["requires"] = validate_requires(e["requires"])
    if not isinstance(e.get("from_user", False), bool):
        raise LedgerError("from_user must be true or false")
    if e.get("stance") not in STANCES:
        raise LedgerError(f"stance must be one of {STANCES}")
    for k in ("reason", "counterargument", "falsifier"):
        if not e.get(k):
            raise LedgerError(f"{k} is required (the pick standard asks for it)")
    e["factors"] = validate_factors(e.get("factors"))
    if e.get("agent") and e.get("projection") is None:
        raise LedgerError("projection is required: the stat or total for props and totals, the picked team's "
                          "margin for spreads and moneylines, with its method")
    if e.get("projection") is not None:
        e["projection"] = validate_projection(e["projection"])
    e["created_at"] = _aware(e.get("created_at") or _now(), "created_at")
    e["id"] = entry_id(e) if e.get("agent") else e.get("id") or entry_id(e)
    return e


def validate_requires(requires) -> list[dict]:
    """Conditions the grader can check from a box score: [{player, status: plays|out}, ...].

    Every item must hold. A list of players in one item means at least one of them must."""
    if not isinstance(requires, list):
        raise LedgerError("requires must be a list of {player, status}")
    out = []
    for i, r in enumerate(requires):
        players = r.get("player") if isinstance(r, dict) else None
        names = players if isinstance(players, list) else [players]
        if not names or not all(isinstance(n, str) and n.strip() for n in names):
            raise LedgerError(f"requires[{i}].player must be a full name or a list of full names")
        if r.get("status") not in REQUIRE_STATUSES:
            raise LedgerError(f"requires[{i}].status must be one of {REQUIRE_STATUSES}")
        out.append(dict(player=players, status=r["status"]))
    return out


def validate_factors(factors) -> list[dict]:
    """At least one factor toward the pick and one against it (the counterargument), each typed."""
    if not factors:
        raise LedgerError("factors are required: list what the call leaned on and what cuts against it")
    out = []
    for i, f in enumerate(factors):
        f = dict(f)
        if not f.get("factor"):
            raise LedgerError(f"factors[{i}].factor (a short label) is required")
        if f.get("kind") not in FACTOR_KINDS:
            raise LedgerError(f"factors[{i}].kind must be one of {FACTOR_KINDS}")
        if f.get("points") not in FACTOR_POINTS:
            raise LedgerError(f"factors[{i}].points must be one of {FACTOR_POINTS}")
        f["weight"] = f.get("weight") or "secondary"
        if f["weight"] not in FACTOR_WEIGHTS:
            raise LedgerError(f"factors[{i}].weight must be one of {FACTOR_WEIGHTS}")
        if f.get("n") is not None and (isinstance(f["n"], bool) or not isinstance(f["n"], int) or f["n"] < 0):
            raise LedgerError(f"factors[{i}].n (sample size) must be a whole number")
        out.append(f)
    if not any(f["points"] == "toward" for f in out):
        raise LedgerError("factors need at least one pointing toward the pick")
    if not any(f["points"] == "against" for f in out):
        raise LedgerError("factors need at least one pointing against the pick (the counterargument)")
    return out


def validate_projection(proj) -> dict:
    proj = dict(proj)
    proj["value"] = _num(proj.get("value"), "projection.value")
    if not proj.get("method"):
        raise LedgerError("projection.method is required (e.g. 'prop_research volume x rate')")
    return proj


def validate_parlay(entry: dict, known: dict) -> dict:
    e = dict(entry)
    e["kind"] = "parlay"
    legs = e.get("legs") or []
    if len(legs) < 2:
        raise LedgerError("a parlay needs at least two legs")
    ids = []
    for leg in legs:
        if isinstance(leg, str):
            lid = leg
        else:
            lid = leg.get("id") or entry_id(validate_single(dict(leg, agent=e.get("agent"))))
            if lid not in known and e.get("agent"):
                lid = next((k for k, v in known.items() if v.get("agent") == e["agent"]
                            and entry_id(v) == lid), lid)
        if lid not in known:
            raise LedgerError(f"parlay leg {lid} is not a logged single; log each leg as a single first")
        if e.get("agent") and known[lid].get("agent") != e["agent"]:
            raise LedgerError("Use the agent's own singles for parlay legs")
        ids.append(lid)
    if len(set(ids)) != len(ids):
        raise LedgerError("parlay repeats a leg")
    e["legs"] = ids
    e["sports"] = sorted({known[i]["sport"] for i in ids})
    e["slate_date"] = e.get("slate_date") or min(known[i]["slate_date"] for i in ids)
    games = defaultdict(int)
    for i in ids:
        games[game_key(known[i])] += 1
    e["same_game_legs"] = any(n > 1 for n in games.values())
    if e["same_game_legs"] and not e.get("correlation_note"):
        raise LedgerError("same-game legs need a correlation_note (how the legs move together)")
    price = e.get("price")
    if price and price.get("odds") is not None:
        _odds(price["odds"], "parlay price.odds")
        price["seen_at"] = _aware(price.get("seen_at"), "parlay price.seen_at")
    if e.get("stance") not in STANCES:
        raise LedgerError(f"stance must be one of {STANCES}")
    for k in ("reason", "counterargument"):
        if not e.get(k):
            raise LedgerError(f"parlay {k} is required")
    priced = bool(price and price.get("odds") is not None)
    status = e.get("status") or ("conditional" if e.get("conditions") else "suggested" if priced else "watchlist")
    if e.get("conditions") and status != "conditional":
        raise LedgerError("a parlay with conditions must have status conditional")
    if status not in STATUSES:
        raise LedgerError(f"status must be one of {STATUSES}")
    if status == "suggested" and not priced:
        raise LedgerError("a suggested parlay needs a price; use status watchlist without one")
    if status == "conditional" and not e.get("conditions"):
        raise LedgerError("a conditional parlay needs its conditions")
    e["status"] = status
    e["created_at"] = _aware(e.get("created_at") or _now(), "created_at")
    e["id"] = entry_id(e) if e.get("agent") else e.get("id") or entry_id(e)
    return e


# ---------------------------------------------------------------- storage

def ledger_path(arg=None) -> Path:
    return Path(arg or os.environ.get("BET_LEDGER") or DEFAULT_LEDGER)


def read_events(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError as err:
                raise LedgerError(f"{path}:{n}: {err}") from None
    return out


def append_events(path: Path, events: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not events:
        return
    prior = path.read_bytes() if path.exists() else b""
    if prior and not prior.endswith(b"\n"):
        prior += b"\n"
    replace_bytes(path, prior + b"".join(json.dumps(ev, sort_keys=True).encode() + b"\n" for ev in events))


RUN_STATUSES = ("ok", "no_picks", "failed")


def runs_path(path: Path) -> Path:
    """Run records live beside the ledger: one line per picks run, so a missing day is visible."""
    return Path(path).with_name("runs.jsonl")


def record_run(path: Path, agent: str, status: str, *, source: str, added: int = 0, reviewed: int = 0,
               sport: str | None = None, stage: str | None = None, summary: str = "", at: str | None = None,
               gaps: list | None = None) -> dict:
    """Append a picks-run record (both agents, worker or CLI). Call inside the ledger transaction.
    `gaps` lists what the run could not get or log, for a run that finished anyway."""
    if agent not in AGENTS:
        raise LedgerError("run agent must be claude or gpt")
    if status not in RUN_STATUSES:
        raise LedgerError(f"run status must be one of {RUN_STATUSES}")
    run = dict(at=_aware(at, "at") if at else _now(), agent=agent, status=status, source=source,
               added=int(added), reviewed=int(reviewed), sport=sport, stage=stage, summary=str(summary)[:500])
    if gaps:
        kept = gaps if len(gaps) <= 12 else [*gaps[:11], f"{len(gaps) - 11} more not listed"]
        run["gaps"] = [str(g)[:300] for g in kept]
    rp = runs_path(path)
    prior = rp.read_bytes() if rp.exists() else b""
    if prior and not prior.endswith(b"\n"):
        prior += b"\n"
    replace_bytes(rp, prior + json.dumps(run, sort_keys=True).encode() + b"\n")
    return run


def read_runs(path: Path) -> list[dict]:
    rp = runs_path(path)
    if not rp.exists():
        return []
    return [json.loads(x) for x in rp.read_text(encoding="utf-8").splitlines() if x.strip()]


def fold(events: list[dict]) -> dict[str, dict]:
    """Current state of every entry, in creation order."""
    state: dict[str, dict] = {}
    for ev in events:
        kind, eid = ev.get("event"), ev.get("id")
        if kind == "suggest":
            if eid in state:
                raise LedgerError(f"duplicate entry {eid}")
            state[eid] = dict(ev["entry"], close=None, settlement=None, voided=None)
        elif eid not in state:
            raise LedgerError(f"{kind} event for unknown entry {eid}")
        elif kind == "close":
            state[eid]["close"] = ev["close"]
        elif kind == "settle":
            state[eid]["settlement"] = ev["settlement"]
        elif kind == "void":
            state[eid]["voided"] = ev["void"]
        elif kind == "annotate":
            state[eid].update(ev["annotation"])
        else:
            raise LedgerError(f"unknown event {kind!r}")
    return state


# ---------------------------------------------------------------- grading

def grade_value(side: str, line: float, actual: float) -> str:
    diff = actual - line
    if diff == 0:
        return "push"
    return "win" if (diff > 0) == (side == "over") else "loss"


def grade_game(entry: dict, away_pts: float, home_pts: float) -> str:
    g, sel, market = entry["game"], entry["selection"], entry["market"]
    if market == "total":
        return grade_value(sel["side"], sel["line"], away_pts + home_pts)
    mine, theirs = (away_pts, home_pts) if sel["team"] == g["away"] else (home_pts, away_pts)
    if market == "team_total":
        return grade_value(sel["side"], sel["line"], mine)
    margin = mine - theirs + (sel["line"] if market == "spread" else 0)
    return "push" if margin == 0 else "win" if margin > 0 else "loss"


def grade_parlay(parlay: dict, singles: dict) -> dict | None:
    results = []
    for lid in parlay["legs"]:
        s = singles[lid]
        res = "void" if s.get("voided") else (s.get("settlement") or {}).get("result")
        if res is None:
            return None
        results.append((lid, res))
    if any(r == "loss" for _, r in results):
        result = "loss"
    elif all(r in ("void", "push") for _, r in results):
        result = "push"
    else:
        result = "win"
    live = [lid for lid, r in results if r == "win"]
    decimal = None
    prices = [(singles[lid].get("price") or {}).get("odds") for lid in live]
    if result == "win" and all(p is not None for p in prices):
        decimal = 1.0
        for p in prices:
            decimal *= american_to_decimal(p)
    return dict(result=result, legs={lid: r for lid, r in results}, graded_decimal=decimal)


def _profit(entry: dict, state: dict | None = None) -> float | None:
    """Flat 1-unit shadow profit; None when the entry is not unit-eligible.

    Eligibility does not depend on the outcome: a single needs its price; a parlay needs every
    leg priced (so a void or push leg can always be repriced). A parlay whose legs all hit is
    paid at its own quoted price when one was logged, else at the product of the leg prices.
    """
    s = entry.get("settlement") or {}
    res = "void" if entry.get("voided") else s.get("result")
    odds = (entry.get("price") or {}).get("odds")
    if entry["kind"] == "parlay":
        eligible = state is not None and all((state[i].get("price") or {}).get("odds") is not None
                                             for i in entry["legs"])
    else:
        eligible = odds is not None
    if not eligible or res is None:
        return None
    if res in ("push", "void"):
        return 0.0
    if res == "loss":
        return -1.0
    if entry["kind"] == "parlay":
        if odds is not None and all(r == "win" for r in s.get("legs", {}).values()):
            return american_to_decimal(odds) - 1.0
        return s["graded_decimal"] - 1.0
    return american_to_decimal(odds) - 1.0


def clv(entry: dict) -> dict | None:
    """Closing-line value of a single. Shadow grading only; never shown with picks."""
    close, sel = entry.get("close"), entry["selection"]
    if not close or entry["kind"] != "single":
        return None
    out = {}
    taken_line, close_line = sel.get("line"), close.get("line")
    if entry["market"] != "moneyline" and taken_line is not None and close_line is not None:
        if sel["side"] == "over":
            out["line_points"] = round(close_line - taken_line, 2)
        else:   # under, or a team's spread: a lower closing number means we got the better one
            out["line_points"] = round(taken_line - close_line, 2)
    taken = (entry.get("price") or {}).get("odds")
    same_line = entry["market"] == "moneyline" or taken_line == close_line
    if taken is not None and same_line and close.get("odds") is not None and close.get("other_side_odds") is not None:
        try:
            fair = float(devig([close["odds"], close["other_side_odds"]], "power")[0])
        except ValueError as err:
            out["price_note"] = f"closing prices not usable: {err}"
        else:
            out["close_fair_prob"] = round(fair, 4)
            out["price_prob"] = round(fair - american_to_prob(taken), 4)
    elif taken is not None and not same_line:
        out["price_note"] = "closing line moved off the taken line; line CLV only"
    return out or None


# ---------------------------------------------------------------- settle from builder logs

def _norm(s: str) -> str:
    """Letters and digits only; NFKD splits accents off, so "Jokic" matches "Jokić"."""
    return "".join(ch for ch in unicodedata.normalize("NFKD", s.lower()) if ch.isalnum())


def _game_day(game: dict) -> str | None:
    """US calendar date of a builder game from its completed_at (UTC).

    Builders set completed_at to kickoff + 4 h (NFL), tip + 3 h (NBA) or, without a schedule,
    game day + 33 h (NBA). Ten hours back lands on the game's US date for every slot from a
    9:30 am ET London kickoff to a 10:30 pm ET tip, in standard and daylight time.
    """
    if game.get("date"):
        return game["date"][:10]
    done = datetime.fromisoformat(game["completed_at"]).astimezone(timezone.utc)
    return (done - timedelta(hours=10)).date().isoformat()


def _player_match(players: dict, entry: dict):
    sel = entry["selection"]
    want = _norm(sel["player"])
    hits = [k for k, v in players.items()
            if (sel.get("log_key") and k == sel["log_key"]) or want in (_norm(k), _norm(v.get("name") or ""))]
    return players[hits[0]] if len(hits) == 1 else None     # exact identity only; otherwise left open


def results_from_logs(logs: dict, entries: dict, *, regrade: bool = False) -> tuple[dict, dict, list[str]]:
    """Return ({entry_id: (result, actual)}, {game_key: (away, home)}, notes) from builder output.

    NBA gaps are games the player did not play: the prop is void. NFL gaps also cover an active
    player with no target, carry or pass, so they stay open until a box score settles them.
    """
    players = logs.get("players", {})
    props, scores, notes = {}, {}, []
    for p in players.values():
        for g in p.get("games", []):
            c, day = g.get("context", {}), _game_day(g)
            if not (_finite(c.get("team_points")) and _finite(c.get("opponent_points"))) or not day:
                continue
            if c.get("venue") in ("home", "neutral"):
                scores[f"{day}:{c['opponent']}@{c['team']}"] = (c["opponent_points"], c["team_points"])
            if c.get("venue") in ("away", "neutral"):   # neutral: either listing order matches
                scores[f"{day}:{c['team']}@{c['opponent']}"] = (c["team_points"], c["opponent_points"])
    for eid, e in entries.items():
        if e["kind"] != "single" or e["market"] != "player_prop" or e.get("voided"):
            continue
        if e.get("settlement") and not regrade:
            continue
        p = _player_match(players, e)
        if p is None:
            continue
        g_ = e["game"]
        teams = {g_["away"], g_["home"]}
        match = [g for g in p.get("games", [])
                 if (e["game"].get("game_id") and g["game_id"] == e["game"]["game_id"])
                 or (_game_day(g) == g_["date"] and {g["context"].get("team"), g["context"].get("opponent")} == teams)]
        gap = [x for x in p.get("gaps", []) if x.get("date") == g_["date"] and x.get("team") in teams]
        if match:
            g = match[0]
            if g.get("participated") is False:
                props[eid] = ("void", None)
                continue
            actual = g["stats"].get(e["selection"]["stat"])
            if actual is None:
                notes.append(f"{eid}: stat {e['selection']['stat']} missing in logs; left open")
                continue
            if not _finite(actual):
                notes.append(f"{eid}: stat {e['selection']['stat']} is not a finite number in logs "
                             f"({actual!r}); left open")
                continue
            props[eid] = (grade_value(e["selection"]["side"], e["selection"]["line"], actual), actual)
        elif gap and e["sport"] == "nba":
            props[eid] = ("void", None)
        elif gap:
            notes.append(f"{eid}: no play-by-play event for {e['selection']['player']} (inactive, or active "
                         "with zero volume); left open: settle with --stat 0 or --dnp from a box score")
    return props, scores, notes


# ---------------------------------------------------------------- reporting

def comparisons(state, since=None):
    """Pair singles at the same threshold, expressing spreads from the away side."""
    groups = defaultdict(lambda: defaultdict(list))
    for eid, e in state.items():
        if (e["kind"] != "single" or e.get("agent") not in AGENTS or e.get("voided")
                or since and e["slate_date"] < since):
            continue
        sel, market = e["selection"], e["market"]
        side, line = sel["side"], sel.get("line")
        subject = ""
        if market == "player_prop":
            subject = (sel["player"].casefold(), sel["stat"].casefold())
        elif market == "team_total":
            subject = sel["team"]
        elif market in ("spread", "moneyline"):
            side = sel["team"]
            if market == "spread" and side == e["game"]["home"]:
                line = -line
        key = (e["sport"], game_key(e), market, subject, _line_key(line))
        groups[key][e["agent"]].append((eid, side))
    pairs = []
    for group in groups.values():
        for cid, cside in group["claude"]:
            for gid, gside in group["gpt"]:
                pairs.append(dict(claude=cid, gpt=gid,
                                  relation="consensus" if cside == gside else "opposing"))
    return pairs


def summarize(state: dict, since: str | None = None, *, full_state: dict | None = None) -> dict:
    relations = defaultdict(set)
    for pair in comparisons(state, since):
        for agent in AGENTS:
            relations[pair[agent]].add(pair["relation"])
    rows = defaultdict(lambda: dict(n=0, win=0, loss=0, push=0, void=0, open=0,
                                    priced=0, units=0.0, clv_pts=[], clv_prob=[], beat_close=0, clv_n=0))

    def add(key, e):
        r = rows[key]
        r["n"] += 1
        res = "void" if e.get("voided") else (e.get("settlement") or {}).get("result")
        r[res or "open"] += 1
        p = _profit(e, state if full_state is None else full_state)
        if p is not None and res in ("win", "loss"):
            r["priced"] += 1
            r["units"] += p
        c = clv(e) if e["kind"] == "single" else None
        if c and ("line_points" in c or "price_prob" in c):
            if "line_points" in c:
                r["clv_pts"].append(c["line_points"])
            if "price_prob" in c:
                r["clv_prob"].append(c["price_prob"])
            beat = c.get("line_points", 0) > 0 or (c.get("line_points", 0) == 0 and c.get("price_prob", 0) > 0)
            r["clv_n"] += 1
            r["beat_close"] += int(beat)

    for e in state.values():
        if since and e["slate_date"] < since:
            continue
        agent = e.get("agent") or "unattributed"
        add(("agent", agent, e["kind"]), e)
        add(("combined", e["kind"]), e)
        for relation in relations[e["id"]]:
            add((relation, agent), e)
        if e["kind"] == "single":
            for key in (("all singles",), ("sport", e["sport"]), ("market", e["sport"], e["market"]),
                        ("stance", e["stance"]), ("status", e["status"])):
                add(key, e)
            seen = set()
            for f in e.get("factors") or []:
                for key in (("factor", f["kind"], f["points"]), ("factor", f["kind"], f["points"], f["weight"])):
                    if key not in seen:
                        seen.add(key)
                        add(key, e)
        else:
            add(("parlays", "same-game" if e["same_game_legs"] else "multi-game"), e)
            add(("parlays",), e)
    out = {}
    for key, r in rows.items():
        decided = r["win"] + r["loss"]
        out[" / ".join(key)] = dict(
            entries=r["n"], win=r["win"], loss=r["loss"], push=r["push"], void=r["void"], open=r["open"],
            hit_rate=round(r["win"] / decided, 3) if decided else None,
            flat_units=round(r["units"], 2) if r["priced"] else None, priced_decided=r["priced"],
            clv_line_pts_mean=round(statistics.mean(r["clv_pts"]), 2) if r["clv_pts"] else None,
            clv_prob_mean=round(statistics.mean(r["clv_prob"]), 4) if r["clv_prob"] else None,
            beat_close=f"{r['beat_close']}/{r['clv_n']}" if r["clv_n"] else None)
    return out


def projection_errors(state: dict, since: str | None = None) -> dict:
    """Actual minus projection for settled singles that carried a numeric projection, by market/stat."""
    groups = defaultdict(list)
    for e in state.values():
        s = e.get("settlement") or {}
        if (e["kind"] != "single" or e.get("voided") or not e.get("projection") or since and e["slate_date"] < since
                or not isinstance(s.get("actual"), (int, float))):
            continue
        key = f"{e['sport']} / {e['selection'].get('stat') or e['market']}"
        line, proj = e["selection"].get("line"), e["projection"]["value"]
        actual = s["actual"]
        correct = None if line in (None, actual, proj) else (proj > line) == (actual > line)
        for group in (key, f"{e.get('agent') or 'unattributed'} / {key}"):
            groups[group].append((actual - proj, correct))
    out = {}
    for key, rows in groups.items():
        errs = [r[0] for r in rows]
        sides = [r[1] for r in rows if r[1] is not None]
        out[key] = dict(n=len(rows), mean_error=round(statistics.mean(errs), 2),
                        mean_abs_error=round(statistics.mean(abs(x) for x in errs), 2),
                        projection_side_right=f"{sum(sides)}/{len(sides)}" if sides else None)
    return out


def render_markdown(summary: dict, state: dict, since: str | None = None) -> str:
    lines = ["# Prediction accuracy", "",
             "Hit rate = wins divided by wins plus losses. Pushes, voids and open calls are excluded.",
             "Combined counts both agents' calls. Watchlist and conditional calls are included and broken out below.",
             "", "| Group | W-L | Decided | Hit rate | Push | Void | Open |",
             "|---|---|---|---|---|---|---|"]
    for key, r in sorted(summary.items()):
        if key.startswith(("agent /", "combined /", "consensus /", "opposing /", "status /")):
            rate = "N/A" if r["hit_rate"] is None else f"{r['hit_rate']:.1%}"
            lines.append(f"| {key} | {r['win']}-{r['loss']} | {r['win'] + r['loss']} | {rate} | "
                         f"{r['push']} | {r['void']} | {r['open']} |")
    detail = ["", "<details>", "<summary>Full breakdown and price diagnostics</summary>", "",
             "Historical results describe the past; they are not probabilities. Flat units are a "
             "1-unit bookkeeping convention, not a stake size. CLV is grading data only.", "",
             "| Group | Entries | W-L-P | Void | Open | Hit rate | Flat units (priced n) | CLV pts | CLV prob | Beat close |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for k in sorted(summary):
        r = summary[k]
        detail.append(f"| {k} | {r['entries']} | {r['win']}-{r['loss']}-{r['push']} | {r['void']} | {r['open']} | "
                     f"{'' if r['hit_rate'] is None else r['hit_rate']} | "
                     f"{'' if r['flat_units'] is None else r['flat_units']} ({r['priced_decided']}) | "
                     f"{'' if r['clv_line_pts_mean'] is None else r['clv_line_pts_mean']} | "
                     f"{'' if r['clv_prob_mean'] is None else r['clv_prob_mean']} | {r['beat_close'] or ''} |")
    pairs = comparisons(state, since)
    lines += ["", "Each comparison pairs two singles at the same line.",
              "", "## Matched singles", "", "| Relation | Claude | GPT |", "|---|---|---|"]
    lines += [f"| {p['relation']} | {p['claude']} | {p['gpt']} |" for p in pairs]
    errs = projection_errors(state, since)
    if errs:
        lines += ["", "## Projection error (actual minus projection)", "",
                  "| Group | n | Mean error | Mean abs error | Projection on the right side of the line |", "|---|---|---|---|---|"]
        lines += [f"| {k} | {r['n']} | {r['mean_error']} | {r['mean_abs_error']} | {r['projection_side_right'] or ''} |"
                  for k, r in sorted(errs.items())]
    lines += detail + ["", "</details>"]
    lines += ["", "## Entries", "", "| Id | Agent | Slate | Pick | Stance | Status | Result | Actual |", "|---|---|---|---|---|---|---|---|"]
    for eid, e in state.items():
        if since and e["slate_date"] < since:
            continue
        s = e.get("settlement") or {}
        res = "void" if e.get("voided") else s.get("result", "open")
        lines.append(f"| {eid} | {e.get('agent') or 'unattributed'} | {e['slate_date']} | {describe(e, state)} | {e['stance']} | {e['status']} | {res} | "
                     f"{'' if s.get('actual') is None else s['actual']} |")
    return "\n".join(lines) + "\n"


def describe(e: dict, state: dict | None = None) -> str:
    if e["kind"] == "parlay":
        return "Parlay: " + " + ".join(describe(state[i]) if state else i for i in e["legs"])
    sel, g = e["selection"], e["game"]
    odds = (e.get("price") or {}).get("odds")
    flag = f", outside {PREFERRED_ODDS}" if outside_preferred_odds(e) else ""
    if flag and odds <= PARLAY_LEG_ODDS:
        flag += ", parlay leg"
    price = f" ({odds:+d}{flag})" if isinstance(odds, int) else ""
    if e["market"] == "player_prop":
        return f"{sel['player']} {sel['side']} {sel['line']} {sel['stat']}{price}"
    if e["market"] == "total":
        return f"{g['away']}@{g['home']} {sel['side']} {sel['line']}{price}"
    if e["market"] == "team_total":
        return f"{sel['team']} team total {sel['side']} {sel['line']}{price}"
    if e["market"] == "spread":
        return f"{sel['team']} {sel['line']:+g}{price}"
    return f"{sel['team']} ML{price}"


# ---------------------------------------------------------------- commands

def cmd_add(args) -> int:
    path = ledger_path(args.ledger)
    state = fold(read_events(path))
    board = json.loads(Path(args.board).read_text(encoding="utf-8"))
    items = board.get("entries", board) if isinstance(board, dict) else board
    new, known = [], {k: v for k, v in state.items() if v["kind"] == "single"}
    # Recompute keys in memory for agent-tagged v1 events. Keep stored ids for leg references.
    existing = {entry_id(e): eid for eid, e in state.items() if e.get("agent") in AGENTS}
    shared = managed(path)
    for raw in items:
        if (shared or "agent" in raw) and raw.get("agent") not in AGENTS:
            raise LedgerError("agent must be claude or gpt")
        if raw.get("agent") and raw.get("id"):
            raise LedgerError("Omit id for new agent recommendations")
        kind = raw.get("kind", "single")
        e = validate_parlay(raw, known) if kind == "parlay" else validate_single(raw)
        if e["id"] in existing or e["id"] in state:
            e["id"] = existing.get(e["id"], e["id"])
            print(f"skip (already logged): {e['id']} {describe(e, {**known})}")
            continue
        e["ledger_version"] = LEDGER_VERSION
        existing[e["id"]] = e["id"]
        new.append(e)
        if kind != "parlay":
            known[e["id"]] = e
    append_events(path, [dict(event="suggest", id=e["id"], at=_now(), entry=e) for e in new])
    for e in new:
        print(f"logged {e['id']}: {describe(e, known)} [{e['stance']}, {e['status']}]")
    if not getattr(args, "no_run_record", False):
        by_agent = defaultdict(list)
        for raw in items:
            if raw.get("agent") in AGENTS:
                by_agent[raw["agent"]].append(raw)
        for agent, raws in by_agent.items():
            added = sum(1 for e in new if e.get("agent") == agent)
            if not added:              # an identical retry is not a new run
                continue
            sports = sorted({r.get("sport") for r in raws if r.get("sport")})
            record_run(path, agent, "ok", source="cli add", added=added, sport=",".join(sports) or None,
                       summary=f"{added} logged, {len(raws) - added} already logged")
    return 0


def cmd_run(args) -> int:
    """Record a picks run that logged nothing (or failed), so the daily brief can tell it from no run."""
    run = record_run(ledger_path(args.ledger), args.agent, args.status, source=args.source,
                     sport=args.sport, summary=args.summary)
    print(f"recorded run {run['agent']} {run['status']} at {run['at']}")
    return 0


def cmd_close(args) -> int:
    path = ledger_path(args.ledger)
    state = fold(read_events(path))
    if args.entry not in state or state[args.entry]["kind"] != "single":
        raise LedgerError(f"no single entry {args.entry}")
    close = dict(line=None if args.line is None else _num(args.line, "--line"), odds=_odds(args.odds, "--odds"), other_side_odds=_odds(args.other_odds, "--other-odds"),
                 book=args.book, seen_at=_aware(args.seen_at, "--seen-at"), source=args.source)
    append_events(path, [dict(event="close", id=args.entry, at=_now(), close=close)])
    print(f"recorded close for {args.entry}: line {close['line']}, {close['book']} at {close['seen_at']}")
    return 0


def sep_ok(key, val):
    return ":" in key and "@" in key and "-" in val


def _settlement(result, actual, source, source_at, how):
    return dict(result=result, actual=actual, source=source, source_at=source_at, method=how, graded_at=_now())


def cmd_settle(args, eligible=None) -> int:
    path = ledger_path(args.ledger)
    state = fold(read_events(path))
    targets = state if eligible is None else {k: state[k] for k in eligible}
    source_at = _aware(args.source_at, "--source-at") if args.source_at else None
    events, notes = [], []
    scores = {}
    for item in args.score or []:
        key, _, val = item.partition("=")
        a, _, h = val.partition("-")
        if not sep_ok(key, val):
            raise LedgerError(f"--score expects DATE:AWAY@HOME=AWAY_PTS-HOME_PTS, got {item!r}")
        scores[key] = (_num(a, "--score away points"), _num(h, "--score home points"))
    settled = {}
    for lf in args.logs or []:
        logs = json.loads(Path(lf).read_text(encoding="utf-8"))
        props, sc, n = results_from_logs(logs, targets, regrade=args.regrade)
        notes += n
        for k, v in sc.items():
            scores.setdefault(k, v)
        ref = f"{lf} (generated {logs.get('generated_at', 'unknown')})"
        for eid, (res, actual) in props.items():
            settled[eid] = _settlement(res, actual, ref, logs.get("generated_at"), "builder logs")
    for item in args.stat or []:
        eid, _, val = item.partition("=")
        e = state.get(eid)
        if not e or e["market"] != "player_prop":
            raise LedgerError(f"--stat: {eid} is not a player prop")
        actual = _num(val, f"--stat {eid}")
        settled[eid] = _settlement(grade_value(e["selection"]["side"], e["selection"]["line"], actual), actual,
                                   args.source, source_at, "manual stat")
    for eid in args.dnp or []:
        settled[eid] = _settlement("void", None, args.source, source_at, "did not play")
    for eid, e in targets.items():
        if (e["kind"] == "single" and e["market"] in GAME_MARKETS and eid not in settled
                and not e.get("voided")):
            key = game_key(e)
            if key in scores:
                a, h = scores[key]
                settled[eid] = _settlement(grade_game(e, a, h), f"{a:g}-{h:g}",
                                           args.source or "builder logs", source_at, "final score")
    if (args.stat or args.dnp or args.score) and not args.source:
        raise LedgerError("manual results need --source (where the box score or final came from)")
    checked = set(args.requires_met or []) if eligible is None else set(eligible)   # the grader has checked its own
    for eid, s in settled.items():
        if eid not in state:
            raise LedgerError(f"unknown entry {eid}")
        if state[eid].get("requires") and eid not in checked and not state[eid].get("settlement"):
            notes.append(f"{eid}: left open, its requires is unchecked: grade it with settle_ledger.py, or if you "
                         "checked who played add --requires-met ID (void it instead if the condition failed)")
            continue
        cur = state[eid].get("settlement")
        if cur and cur["result"] == s["result"] and cur.get("actual") == s.get("actual"):
            continue
        if cur and not args.regrade:
            notes.append(f"{eid}: already settled {cur['result']}; pass --regrade to change it")
            continue
        events.append(dict(event="settle", id=eid, at=_now(), settlement=s))
        state[eid]["settlement"] = s
    events += refresh_parlays(state)
    append_events(path, events)
    for ev in events:
        print(f"settled {ev['id']}: {ev['settlement']['result']} ({describe(state[ev['id']], state)})")
    for n in notes:
        print(f"note: {n}")
    open_ = [eid for eid, e in state.items() if not e.get("settlement") and not e.get("voided")]
    print(f"{len(events)} settled now; {len(open_)} open")
    return 0


def refresh_parlays(state: dict) -> list[dict]:
    """Parlay settlements are derived from their legs: re-derive them after any leg change."""
    events = []
    for eid, e in state.items():
        if e["kind"] == "parlay" and not e.get("voided"):
            g = grade_parlay(e, state)
            cur = e.get("settlement") or {}
            if g and any(cur.get(k) != g[k] for k in ("result", "legs", "graded_decimal")):
                s = dict(g, actual=None, method="from legs", graded_at=_now())
                events.append(dict(event="settle", id=eid, at=_now(), settlement=s))
                state[eid]["settlement"] = s
    return events


def void_entry(state: dict, eid: str, kind: str, reason: str, source: str | None = None) -> dict:
    """Void an entry in `state` and return its event. Call refresh_parlays(state) afterwards."""
    if kind not in VOID_KINDS:
        raise LedgerError(f"void kind must be one of {VOID_KINDS}")
    void = dict(kind=kind, reason=reason, **({"source": source} if source else {}))
    state[eid]["voided"] = void
    return dict(event="void", id=eid, at=_now(), void=void)


def cmd_void(args) -> int:
    path = ledger_path(args.ledger)
    state = fold(read_events(path))
    e = state.get(args.entry)
    if not e:
        raise LedgerError(f"no entry {args.entry}")
    if e.get("voided"):
        raise LedgerError(f"{args.entry} is already void: {e['voided'].get('reason', '')}")
    if args.kind == "failed_condition":
        if not e.get("conditions"):
            raise LedgerError("only an entry logged with conditions can fail one")
        if not args.source:
            raise LedgerError("a failed condition needs --source (what shows that it failed)")
    elif e.get("settlement") and (e.get("from_user")
                                  or not any(r["action"] == "withdraw" for r in e.get("reviews") or [])):
        # Without this a graded loss could be voided as "withdrawn" after the fact.
        raise LedgerError(f"{args.entry} is already graded and its agent never withdrew it")
    events = [void_entry(state, args.entry, args.kind, args.reason, args.source)]
    append_events(path, events + refresh_parlays(state))
    was = (e.get("settlement") or {}).get("result")
    print(f"voided {args.entry}" + (f" (was {was})" if was else ""))
    return 0


def cmd_reinstate(args) -> int:
    """Put bets the user supplied back in the record after an agent's review withdrew them. Written as
    annotate events, so every reader of the ledger folds them; the review and the void stay in the history."""
    path = ledger_path(args.ledger)
    state = fold(read_events(path))
    events = []
    for eid in dict.fromkeys(args.entry):
        e = state.get(eid)
        if not e:
            raise LedgerError(f"no entry {eid}")
        void = e.get("voided")
        if not void or void.get("kind") != "withdrawn":
            raise LedgerError(f"{eid} was not withdrawn, so there is nothing to reinstate")
        at = _now()
        note = dict(voided=None, from_user=True, reinstated=dict(at=at, reason=args.reason, was=void))
        e.update(note)
        events.append(dict(event="annotate", id=eid, at=at, annotation=note))
    reopened = []
    for pid, p in state.items():      # a leg that is open again leaves its parlay undecided
        if p["kind"] == "parlay" and p.get("settlement") and grade_parlay(p, state) is None:
            p["settlement"] = None
            reopened.append(dict(event="annotate", id=pid, at=_now(), annotation=dict(settlement=None)))
    append_events(path, events + reopened + refresh_parlays(state))
    for ev in events:
        print(f"reinstated {ev['id']}: {describe(state[ev['id']], state)}")
    return 0


def cmd_annotate(args) -> int:
    """Add or replace structured factors / projection on an entry before it is settled."""
    path = ledger_path(args.ledger)
    state = fold(read_events(path))
    e = state.get(args.entry)
    if not e:
        raise LedgerError(f"no entry {args.entry}")
    if e.get("settlement") or e.get("voided"):
        raise LedgerError("annotate only before the result: reasons added afterwards would be hindsight")
    data = json.loads(Path(args.file).read_text(encoding="utf-8"))
    ann = {}
    if "factors" in data:
        ann["factors"] = validate_factors(data["factors"])
    if data.get("projection") is not None:
        ann["projection"] = validate_projection(data["projection"])
    if not ann:
        raise LedgerError("annotation file needs factors and/or projection")
    append_events(path, [dict(event="annotate", id=args.entry, at=_now(), annotation=ann)])
    print(f"annotated {args.entry}: {', '.join(ann)}")
    return 0


def cmd_attribute(args) -> int:
    """Credit an entry that was logged without an author. Written as an annotate event, so every
    reader of the ledger folds it; grades, reasoning and ids stay as they are."""
    path = ledger_path(args.ledger)
    state = fold(read_events(path))
    e = state.get(args.entry)
    if not e:
        raise LedgerError(f"no entry {args.entry}")
    if args.agent not in AGENTS:
        raise LedgerError(f"agent must be one of {', '.join(AGENTS)}")
    if e.get("agent") == args.agent:
        print(f"{args.entry} is already credited to {args.agent}")
        return 0
    if e.get("agent"):
        raise LedgerError(f"{args.entry} is already credited to {e['agent']}; attribute only fills a missing author")
    note = dict(agent=args.agent, reason=args.reason, at=_now())
    append_events(path, [dict(event="annotate", id=args.entry, at=note["at"],
                              annotation=dict(agent=args.agent, attribution=note))])
    print(f"attributed {args.entry} to {args.agent}")
    return 0


def cmd_report(args) -> int:
    state = fold(read_events(ledger_path(args.ledger)))
    summary = summarize(state, args.since)
    if args.markdown:
        Path(args.markdown).write_text(render_markdown(summary, state, args.since), encoding="utf-8")
    print(json.dumps(dict(summary=summary, comparisons=comparisons(state, args.since), projection_errors=projection_errors(state, args.since)), indent=1))
    return 0


def cmd_list(args) -> int:
    state = fold(read_events(ledger_path(args.ledger)))
    for eid, e in state.items():
        s = e.get("settlement") or {}
        res = "void" if e.get("voided") else s.get("result", "open")
        if args.open and res != "open":
            continue
        print(f"{eid}  {e['slate_date']}  {res:5}  {e['stance']:6} {e['status']:11} {describe(e, state)}")
    return 0


def accuracy_windows(state, today):
    """Accuracy by period. Voided calls (withdrawn, failed condition) count in no hit rate."""
    lines = ["", "## Accuracy windows through " + today.isoformat(), ""]
    windows = {}
    for n in (7, 30):
        windows[f"{n} days"] = {k: e for k, e in state.items()
                                if (today - timedelta(days=n-1)).isoformat() <= e["slate_date"] <= today.isoformat()}
    for sport, month in (("nba", 10), ("nfl", 8)):
        start = date(today.year - int(today.month < month), month, 1)
        windows[f"{sport.upper()} since {start}"] = {
            k: e for k, e in state.items() if e.get("sport") == sport and
            start.isoformat() <= e["slate_date"] <= today.isoformat()}
    for label, subset in windows.items():
        lines += [f"### {label}", "", "| Group | W-L | Decisions | Hit rate |", "|---|---:|---:|---:|"]
        for group, row in sorted(summarize(subset, full_state=state).items()):
            if group.split(" / ")[0] in {"combined", "agent", "sport", "market", "consensus", "opposing"}:
                rate = "-" if row["hit_rate"] is None else f"{row['hit_rate']:.1%}"
                lines.append(f"| {group} | {row['win']}-{row['loss']} | {row['win']+row['loss']} | {rate} |")
        lines += ["", "| Projection | n | MAE |", "|---|---:|---:|"]
        for stat, row in sorted(projection_errors(subset).items()):
            lines.append(f"| {stat} | {row['n']} | {row['mean_abs_error']} |")
        lines.append("")
    lines += ["## Reviews (a revised call is graded as first logged; a withdrawn call is void unless reinstated)", ""]
    for eid, entry in state.items():
        for review in entry.get("reviews", []):
            lines.append(f"- {eid} {review['at']} {review['action']}")
        if back := entry.get("reinstated"):
            lines.append(f"- {eid} {back['at']} reinstated")
    return "\n".join(lines)


def update_report(path):
    state = fold(read_events(path))
    from zoneinfo import ZoneInfo
    today = datetime.now(ZoneInfo("America/New_York")).date()
    try:  # grades are already written: a bad context file must not stop them from being reported and pushed
        import game_context
        context = game_context.render(state, game_context.read(path))
    except Exception as err:
        print(f"note: game context left out of the report: {type(err).__name__} {err}", file=sys.stderr)
        context = "\n\n## Results by what the game was like\n\ncontext.jsonl could not be read, so this is left out.\n"
    report = render_markdown(summarize(state), state) + context + accuracy_windows(state, today)
    replace_bytes(path.with_name("REPORT.md"), report.encode())


def main(argv=None, *, locked=False, eligible=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", help="Ledger file (default $BET_LEDGER or ledger_data/ledger.jsonl)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="Log suggestions from a JSON board")
    a.add_argument("board")
    a.add_argument("--no-run-record", action="store_true", help="The caller records the run itself")
    ru = sub.add_parser("run", help="Record a picks run with no new entries (no picks, or failed)")
    ru.add_argument("--agent", required=True, choices=AGENTS)
    ru.add_argument("--status", default="no_picks", choices=RUN_STATUSES)
    ru.add_argument("--sport")
    ru.add_argument("--summary", required=True, help="Why nothing was logged, in a sentence")
    ru.add_argument("--source", default="cli")
    c = sub.add_parser("close", help="Record the closing line and prices of a single")
    c.add_argument("--entry", required=True)
    c.add_argument("--line", type=float)
    c.add_argument("--odds", type=int)
    c.add_argument("--other-odds", type=int)
    c.add_argument("--book", required=True)
    c.add_argument("--seen-at", required=True)
    c.add_argument("--source", required=True)
    s = sub.add_parser("settle", help="Grade entries from builder logs or manual results")
    s.add_argument("--logs", action="append", help="nba_game_logs.py / nfl_game_logs.py output; repeatable")
    s.add_argument("--stat", action="append", metavar="ID=VALUE")
    s.add_argument("--score", action="append", metavar="DATE:AWAY@HOME=AWAY_PTS-HOME_PTS")
    s.add_argument("--dnp", action="append", metavar="ID")
    s.add_argument("--source", help="Where manual results came from")
    s.add_argument("--source-at", help="Time of that source (ISO with timezone)")
    s.add_argument("--requires-met", action="append", metavar="ID",
                   help="You checked that this entry's requires held, so grade it")
    s.add_argument("--regrade", action="store_true", help="Replace an existing settlement")
    v = sub.add_parser("void", help="Void an entry that was withdrawn before tip or whose stated condition failed")
    v.add_argument("--entry", required=True)
    v.add_argument("--reason", required=True)
    v.add_argument("--kind", default="withdrawn", choices=VOID_KINDS)
    v.add_argument("--source", help="What shows the condition failed; required with --kind failed_condition")
    re_ = sub.add_parser("reinstate", help="Grade bets the user supplied that an agent's review withdrew")
    re_.add_argument("--entry", required=True, action="append", metavar="ID", help="Repeatable")
    re_.add_argument("--reason", required=True, help="Why, e.g. who asked and when")
    an = sub.add_parser("annotate", help="Add structured factors / projection to an entry before its result")
    an.add_argument("--entry", required=True)
    an.add_argument("--file", required=True, help='JSON with "factors" and/or "projection"')
    at = sub.add_parser("attribute", help="Credit an entry that was logged without an author")
    at.add_argument("--entry", required=True)
    at.add_argument("--agent", required=True, choices=AGENTS)
    at.add_argument("--reason", required=True, help="Why the author is known, e.g. who asked for the pick")
    r = sub.add_parser("report", help="Shadow grading summary")
    r.add_argument("--markdown")
    r.add_argument("--since", help="Only slates on or after this date")
    li = sub.add_parser("list", help="List entries")
    li.add_argument("--open", action="store_true")
    args = ap.parse_args(argv)
    try:
        path = ledger_path(args.ledger).resolve()
        args.ledger = str(path)
        command = dict(add=cmd_add, close=cmd_close, settle=cmd_settle, void=cmd_void, reinstate=cmd_reinstate,
                       annotate=cmd_annotate, attribute=cmd_attribute, report=cmd_report, list=cmd_list, run=cmd_run)[args.cmd]
        if args.cmd == "report" and args.markdown:
            target = Path(args.markdown).resolve()
            if target == path or (managed(path) and target == path.with_name("REPORT.md")):
                raise LedgerError("Choose a separate report path. Managed reports update automatically.")
        if locked and args.cmd == "settle":
            return cmd_settle(args, eligible)
        if locked or args.cmd in ("report", "list"):
            return command(args)
        with transaction(path) as sync:
            result = command(args)
            if sync:
                update_report(path)
        return result
    except (ValueError, SyncError, OSError, subprocess.TimeoutExpired) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
