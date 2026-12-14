"""
nba_team_profile_generator.py — build the LLM prompt for an NBA tactical-identity profile.

Track B (qualitative, scheme-first) tool. Pulls baseline stats from stats.nba.com through the
``nba_api`` package (no web scraping), saves every raw response to a run folder under
``data/tmp/`` as it arrives, distills them into a packet, and formats that packet into a prompt.
Pass the prompt to an LLM; its answer is the profile, with four sections: Offensive Philosophy,
Defensive Scheme, Key Rotation, Exploitable Weaknesses. Save it under
``team_profiles/<season>/<team-slug>.md``.

Pipeline: fetch_raw() -> build_packet() -> build_prompt().
Only fetch_raw() touches the network; everything after it runs on the saved raw files, so
``--from-raw`` rebuilds a prompt offline (into a new ``rebuild-*`` folder; the original run is
never overwritten).

Data windows:
  * stats season   the requested season, or the prior one if no team in the league has played a
                    game yet (e.g. October). A team missing from a table where others have games
                    is an error, not a reason to fall back.
  * baseline        while the team has played fewer than SMALL_SAMPLE_GAMES games, last season's
                    team metrics are shown alongside the current ones.
  * history season  always the season before the requested one, league-wide, so new arrivals
                    keep their prior-team numbers.

Usage
-----
    python nba_team_profile_generator.py BOS
    python nba_team_profile_generator.py "golden state" --season 2025-26
    python nba_team_profile_generator.py LAL --no-playtypes
    python nba_team_profile_generator.py --from-raw data/tmp/BOS_2026-27_20261006-120000
    python nba_team_profile_generator.py DEN --stdout > prompt.md

Requires: nba_api (``pip install nba_api``) for fetching; ``--from-raw`` needs only the stdlib.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import random
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import Any, Protocol

GENERATOR_VERSION = "2"

ENGINE_ROOT = Path(__file__).resolve().parent
DEFAULT_RAW_DIR = ENGINE_ROOT / "data" / "tmp"
PROFILES_DIR = ENGINE_ROOT / "team_profiles"
METRICS_GUIDE = ENGINE_ROOT / "nba_qualitative_metrics.md"

REQUEST_PAUSE_S = 0.6  # stats.nba.com throttles bursts; not a documented safe rate
TIMEOUT_S = 30
RETRIES = 2
PLAYTYPE_FAILURE_LIMIT = 2  # consecutive failures before the remaining play types are skipped

REGULAR = {"season_type_all_star": "Regular Season"}
TEAM_MEASURES = ("Base", "Advanced", "Four Factors", "Opponent")
PLAY_TYPES = ("Transition", "Isolation", "PRBallHandler", "PRRollman", "Postup",
              "Spotup", "Handoff", "Cut", "OffScreen", "OffRebound")
ROTATION_SIZE = 10
SMALL_SAMPLE_GAMES = 20

Record = dict[str, Any]

# (key, label, owning table, higher_is_better, unit). Each metric is read from exactly one table:
# the four tables share column names with different meanings (e.g. Opponent's PLUS_MINUS is the
# negation of Base's), so merging rows would let the last table win. higher_is_better=None marks
# a style metric, ranked high-to-low with no value judgment.
TEAM_METRICS = (
    ("PACE", "Pace (possessions/48)", "Advanced", None, "num"),
    ("OFF_RATING", "Offensive rating (pts/100 poss)", "Advanced", True, "num"),
    ("DEF_RATING", "Defensive rating (pts allowed/100 poss)", "Advanced", False, "num"),
    ("NET_RATING", "Net rating", "Advanced", True, "num"),
    ("EFG_PCT", "eFG%", "Four Factors", True, "pct"),
    ("TM_TOV_PCT", "TOV% (turnovers per possession)", "Four Factors", False, "pct"),
    ("OREB_PCT", "ORB%", "Four Factors", True, "pct"),
    ("FTA_RATE", "FT rate (FTA/FGA, ratio)", "Four Factors", True, "ratio"),
    ("FG3A_RATE", "3PA share of FGA", "Base", None, "pct"),
    ("AST_PCT", "AST% (share of made FGs assisted)", "Advanced", None, "pct"),
    ("OPP_EFG_PCT", "Opponent eFG%", "Four Factors", False, "pct"),
    ("OPP_TOV_PCT", "Opponent TOV% (forced)", "Four Factors", True, "pct"),
    ("OPP_OREB_PCT", "Opponent ORB%", "Four Factors", False, "pct"),
    ("OPP_FTA_RATE", "Opponent FT rate (ratio)", "Four Factors", False, "ratio"),
    ("OPP_FG3A_RATE", "Opponent 3PA share of FGA", "Opponent", None, "pct"),
)
DERIVED = {"FG3A_RATE": ("FG3A", "FGA"), "OPP_FG3A_RATE": ("OPP_FG3A", "OPP_FGA")}


class FetchError(RuntimeError):
    """A request failed, or its response lacked the expected dataset or fields."""


# --------------------------------------------------------------------------------------------
# Seasons and teams
# --------------------------------------------------------------------------------------------

def season_label(start_year: int) -> str:
    return f"{start_year}-{(start_year + 1) % 100:02d}"


def current_season(today: date | None = None) -> str:
    """The season label switches in October, when camps open and the schedule begins."""
    today = today or date.today()
    return season_label(today.year if today.month >= 10 else today.year - 1)


def previous_season(season: str) -> str:
    return season_label(int(season[:4]) - 1)


def team_slug(full_name: str) -> str:
    return "-".join(full_name.lower().replace(".", "").split())


def find_team(query: str) -> Record:
    from nba_api.stats.static import teams  # bundled static data, no network call

    q = query.strip().lower()
    all_teams = teams.get_teams()
    for t in all_teams:
        if q in (t["abbreviation"].lower(), t["nickname"].lower(), t["full_name"].lower()):
            return t
    matches = [t for t in all_teams if q in t["full_name"].lower()]
    if len(matches) == 1:
        return matches[0]
    names = ", ".join(f"{t['abbreviation']} ({t['full_name']})" for t in matches) or "none"
    raise SystemExit(f"Team {query!r} is ambiguous or unknown. Matches: {names}")


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


# --------------------------------------------------------------------------------------------
# Fetch (the only network-dependent stage)
# --------------------------------------------------------------------------------------------

class Client(Protocol):
    def fetch(self, endpoint: str, **params: Any) -> dict[str, list[Record]]: ...


class NbaApiClient:
    """The nba_api endpoints this generator uses. Tests substitute a fake with the same fetch()."""

    ENDPOINTS = {
        "team_stats": ("leaguedashteamstats", "LeagueDashTeamStats"),
        "player_stats": ("leaguedashplayerstats", "LeagueDashPlayerStats"),
        "roster": ("commonteamroster", "CommonTeamRoster"),
        "playtypes": ("synergyplaytypes", "SynergyPlayTypes"),
    }

    def __init__(self) -> None:
        try:
            import requests
            self._classes = {
                name: getattr(importlib.import_module(f"nba_api.stats.endpoints.{module}"), cls)
                for name, (module, cls) in self.ENDPOINTS.items()
            }
        except ImportError as err:
            raise SystemExit("nba_api is not installed. Run: pip install nba_api") from err
        # Timeouts, connection resets and truncated JSON are worth retrying; anything else is not.
        self._transient = (requests.RequestException, ValueError)

    def fetch(self, endpoint: str, **params: Any) -> dict[str, list[Record]]:
        cls = self._classes[endpoint]
        last: Exception | None = None
        for attempt in range(RETRIES + 1):
            time.sleep(REQUEST_PAUSE_S)
            try:
                return cls(timeout=TIMEOUT_S, **params).get_normalized_dict()
            except self._transient as err:
                last = err
                time.sleep(2 ** attempt + random.uniform(0, 0.5))
            except Exception as err:  # nba_api failed to parse an unexpected payload
                raise FetchError(f"{cls.__name__} {params}: malformed response ({err!r})") from err
        raise FetchError(f"{cls.__name__} {params}: failed after {RETRIES + 1} attempts ({last!r})")


class RawRecorder:
    """Runs requests through a client, logs each call, and saves results as they arrive."""

    def __init__(self, client: Client, raw_dir: Path) -> None:
        self.client, self.raw_dir = client, raw_dir
        self.calls: list[Record] = []
        self.data: dict[str, Any] = {}
        raw_dir.mkdir(parents=True, exist_ok=True)

    def save(self, name: str, payload: Any) -> None:
        self.data[name] = payload
        (self.raw_dir / f"{name}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def fetch(self, endpoint: str, datasets: dict[str, str], required: tuple[str, ...],
              **params: Any) -> dict[str, list[Record]]:
        entry: Record = {"endpoint": endpoint, "params": params, "at": _now()}
        self.calls.append(entry)
        try:
            result = self.client.fetch(endpoint, **params)
            missing = [ds for ds in datasets.values() if ds not in result]
            if missing:
                raise FetchError(f"{endpoint} {params}: response lacks dataset(s) {missing}")
            out = {name: result[ds] for name, ds in datasets.items()}
            for name, rows in out.items():
                absent = [f for f in required if rows and f not in rows[0]]
                if absent and name == next(iter(datasets)):
                    raise FetchError(f"{endpoint} {params}: rows lack field(s) {absent}")
        except FetchError as err:
            entry.update(status="error", error=str(err))
            raise
        entry.update(status="ok" if any(out.values()) else "empty",
                     rows={name: len(rows) for name, rows in out.items()})
        return out

    def table(self, name: str, endpoint: str, dataset: str, required: tuple[str, ...],
              **params: Any) -> list[Record]:
        rows = self.fetch(endpoint, {name: dataset}, required, **params)[name]
        self.save(name, rows)
        return rows


def _team_row(rows: list[Record], team_id: int) -> Record | None:
    return next((r for r in rows if r.get("TEAM_ID") == team_id), None)


def _has_games(rows: list[Record], team_id: int) -> bool:
    row = _team_row(rows, team_id)
    return bool(row and (row.get("GP") or 0) > 0)


def season_state(base_rows: list[Record], team_id: int, team_name: str, season: str) -> str:
    """'not_started' only when no team in the league has a game; a lone missing team is an error."""
    if not any((r.get("GP") or 0) > 0 for r in base_rows):
        return "not_started"
    if not _has_games(base_rows, team_id):
        raise FetchError(f"{team_name} has no {season} games in a league table where other "
                         "teams do; refusing to fall back to another season")
    return "played"


def _measure_key(measure: str) -> str:
    return measure.lower().replace(" ", "_")


def fetch_raw(client: Client, team: Record, season: str, raw_dir: Path,
              playtypes: bool = True) -> dict[str, Any]:
    """Fetch every raw table the profile needs, saving each one under raw_dir as it arrives.

    meta.json is written even when a request fails, with status 'failed' and the error, so a
    partial run is never mistaken for a complete one.
    """
    rec = RawRecorder(client, raw_dir)
    tid = team["id"]
    history = previous_season(season)
    meta: Record = {
        "generator_version": GENERATOR_VERSION,
        "team": {k: team[k] for k in ("id", "abbreviation", "full_name")},
        "requested_season": season,
        "stats_season": season,
        "baseline_season": None,
        "history_season": history,
        "roster_season": season,
        "roster_available": True,
        "fallback_reason": None,
        "fetched_at": _now(),
        "status": "failed",
        "warnings": [],
        "calls": rec.calls,
    }

    def league(s: str, measures: tuple[str, ...] = TEAM_MEASURES) -> dict[str, list[Record]]:
        return {m: rec.table(f"league_{_measure_key(m)}_{s}", "team_stats", "LeagueDashTeamStats",
                             ("TEAM_ID", "GP"), season=s, measure_type_detailed_defense=m,
                             per_mode_detailed="PerGame", **REGULAR)
                for m in measures}

    try:
        base = league(season, ("Base",))["Base"]
        if season_state(base, tid, team["full_name"], season) == "not_started":
            meta["stats_season"] = history
            meta["fallback_reason"] = (f"no {season} regular-season games found for any team "
                                       f"at {meta['fetched_at']}")
            league(history)
        else:
            league(season, TEAM_MEASURES[1:])
            if _team_row(base, tid)["GP"] < SMALL_SAMPLE_GAMES:
                meta["baseline_season"] = history
                league(history)
        stats = meta["stats_season"]

        roster = rec.fetch("roster", {"roster": "CommonTeamRoster", "coaches": "Coaches"},
                           ("PLAYER_ID",), team_id=tid, season=season)
        rec.save("roster", roster["roster"])
        rec.save("coaches", roster["coaches"])
        if not roster["roster"]:
            meta["roster_available"] = False
            meta["warnings"].append(f"No {season} roster returned; roster marked unavailable "
                                    "rather than substituted from another season.")

        for m in ("Base", "Advanced"):
            key = _measure_key(m)
            player_params = {"measure_type_detailed_defense": m, "per_mode_detailed": "PerGame",
                             **REGULAR}
            rec.table(f"players_team_{key}_{stats}", "player_stats", "LeagueDashPlayerStats",
                      ("PLAYER_ID",), season=stats, team_id_nullable=tid, **player_params)
            rec.table(f"players_league_{key}_{history}", "player_stats", "LeagueDashPlayerStats",
                      ("PLAYER_ID",), season=history, **player_params)

        if playtypes:
            _fetch_playtypes(rec, stats, meta["warnings"])

        meta["status"] = "partial" if meta["warnings"] else "complete"
    except FetchError as err:
        meta["error"] = str(err)
        raise
    finally:
        rec.save("meta", meta)
    return rec.data


def _fetch_playtypes(rec: RawRecorder, season: str, warnings: list[str]) -> None:
    failures = 0
    for grouping in ("offensive", "defensive"):
        rows: list[Record] = []
        for play_type in PLAY_TYPES:
            if failures >= PLAYTYPE_FAILURE_LIMIT:
                warnings.append(f"{grouping} {play_type}: skipped after repeated play-type failures")
                continue
            try:
                got = rec.fetch("playtypes", {"rows": "SynergyPlayType"}, ("TEAM_ID", "PLAY_TYPE"),
                                season=season, play_type_nullable=play_type,
                                type_grouping_nullable=grouping, player_or_team_abbreviation="T",
                                per_mode_simple="PerGame", **REGULAR)["rows"]
                failures = 0
            except FetchError as err:
                failures += 1
                warnings.append(f"{grouping} {play_type}: unavailable ({err})")
                continue
            kept = [r for r in got if str(r.get("TYPE_GROUPING", grouping)).lower() == grouping]
            if not kept:
                warnings.append(f"{grouping} {play_type}: no rows returned")
            rows += kept
            rec.save(f"playtypes_{grouping}", rows)  # rewritten each call, so partials survive


def load_raw(run_dir: Path) -> dict[str, Any]:
    raw_dir = run_dir / "raw"
    if not (raw_dir / "meta.json").is_file():
        raise SystemExit(f"No raw/meta.json under {run_dir}")
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in raw_dir.glob("*.json")}


# --------------------------------------------------------------------------------------------
# Distill raw tables into a packet (pure; no network)
# --------------------------------------------------------------------------------------------

def _lookup(raw: dict[str, Any], name: str, legacy: str | None = None) -> list[Record]:
    """Current runs name tables by season; version-1 runs used bare names for the stats season."""
    if name in raw:
        return raw[name]
    return raw.get(legacy, []) if legacy else []


def _team_tables(raw: dict[str, Any], season: str | None, legacy: bool = False) -> dict[str, dict[int, Record]]:
    if not season:
        return {}
    tables = {}
    for m in TEAM_MEASURES:
        key = _measure_key(m)
        rows = _lookup(raw, f"league_{key}_{season}", f"league_{key}" if legacy else None)
        tables[m] = {r["TEAM_ID"]: r for r in rows}
    return tables


def _metric_value(row: Record | None, key: str) -> float | None:
    if row is None:
        return None
    if key in DERIVED:
        num, den = (row.get(c) for c in DERIVED[key])
        return num / den if num is not None and den else None
    return row.get(key)


def _rank(tables: dict[str, dict[int, Record]], team_id: int, key: str, measure: str,
          higher_is_better: bool | None) -> Record:
    values = {tid: v for tid, row in tables.get(measure, {}).items()
              if (v := _metric_value(row, key)) is not None}
    out: Record = {"value": values.get(team_id), "rank": None, "tied": False, "of": len(values)}
    if team_id in values:
        mine = values[team_id]
        descending = higher_is_better is not False
        out["rank"] = 1 + sum(1 for v in values.values() if (v > mine if descending else v < mine))
        out["tied"] = sum(1 for v in values.values() if v == mine) > 1
    return out


def _player_rows(base_rows: list[Record], adv_rows: list[Record]) -> dict[int, Record]:
    adv = {p["PLAYER_ID"]: p for p in adv_rows}
    return {p["PLAYER_ID"]: {
        "name": p.get("PLAYER_NAME"),
        "team": p.get("TEAM_ABBREVIATION"),
        "gp": p.get("GP"),
        "mpg": p.get("MIN"),
        "ppg": p.get("PTS"),
        "fg3a": p.get("FG3A"),
        "usg_pct": adv.get(p["PLAYER_ID"], {}).get("USG_PCT"),
        "ts_pct": adv.get(p["PLAYER_ID"], {}).get("TS_PCT"),
    } for p in base_rows}


def _playtype_entries(rows: list[Record], team_id: int) -> list[Record]:
    mine = [r for r in rows if r.get("TEAM_ID") == team_id]
    entries = [{"play_type": r.get("PLAY_TYPE"), "gp": r.get("GP"), "poss": r.get("POSS"),
                "freq": r.get("POSS_PCT"), "ppp": r.get("PPP"), "percentile": r.get("PERCENTILE")}
               for r in mine]
    return sorted(entries, key=lambda e: e["freq"] or 0, reverse=True)


def build_packet(raw: dict[str, Any]) -> Record:
    meta = raw["meta"]
    team = meta["team"]
    tid = team["id"]
    stats, baseline = meta["stats_season"], meta.get("baseline_season")
    history = meta.get("history_season") or previous_season(meta["requested_season"])

    tables = _team_tables(raw, stats, legacy=True)
    base_row = tables["Base"].get(tid)
    if base_row is None:
        raise ValueError(f"{team['full_name']} missing from the {stats} league tables")
    base_tables = _team_tables(raw, baseline)

    metrics = []
    for key, label, measure, higher_is_better, unit in TEAM_METRICS:
        entry: Record = {"key": key, "label": label, "unit": unit,
                         "kind": "style" if higher_is_better is None else "quality",
                         **_rank(tables, tid, key, measure, higher_is_better)}
        if base_tables:
            entry["baseline"] = _rank(base_tables, tid, key, measure, higher_is_better)
        metrics.append(entry)

    with_team = _player_rows(
        _lookup(raw, f"players_team_base_{stats}", "players_base"),
        _lookup(raw, f"players_team_advanced_{stats}", "players_advanced"))
    league_history = _player_rows(_lookup(raw, f"players_league_base_{history}"),
                                  _lookup(raw, f"players_league_advanced_{history}"))
    roster = raw.get("roster", [])
    roster_available = meta.get("roster_available", True) and bool(roster)
    roster_ids = {p.get("PLAYER_ID") for p in roster}

    by_minutes = sorted(with_team, key=lambda pid: (with_team[pid]["mpg"] or 0) * (with_team[pid]["gp"] or 0),
                        reverse=True)
    top = set(by_minutes[:ROTATION_SIZE])
    players = [{**with_team[pid], "top_minutes": pid in top,
                "on_current_roster": (pid in roster_ids) if roster_available else None}
               for pid in by_minutes if pid in top or (roster_available and pid in roster_ids)]

    return {
        "team": team,
        "slug": team_slug(team["full_name"]),
        "generator_version": meta.get("generator_version", "1"),
        "requested_season": meta["requested_season"],
        "stats_season": stats,
        "baseline_season": baseline if base_tables else None,
        "history_season": history,
        "roster_season": meta["roster_season"],
        "roster_available": roster_available,
        "history_available": bool(league_history),
        "fallback_reason": meta.get("fallback_reason") or (
            "stats season differs from the requested season (version-1 run; reason not recorded)"
            if stats != meta["requested_season"] else None),
        "fetched_at": meta["fetched_at"],
        "fetch_status": meta.get("status", "unknown"),
        "record": {"gp": base_row.get("GP"), "w": base_row.get("W"), "l": base_row.get("L")},
        "metrics": metrics,
        "playtypes": {g: _playtype_entries(raw.get(f"playtypes_{g}", []), tid)
                      for g in ("offensive", "defensive")},
        "players": players,
        "roster": [{
            "name": p.get("PLAYER"), "num": p.get("NUM"), "pos": p.get("POSITION"),
            "height": p.get("HEIGHT"), "age": p.get("AGE"), "exp": p.get("EXP"),
            "with_team": p.get("PLAYER_ID") in with_team,
            "history": league_history.get(p.get("PLAYER_ID")),
        } for p in roster],
        "coaches": [{"name": c.get("COACH_NAME"), "role": c.get("COACH_TYPE")}
                    for c in raw.get("coaches", []) if "coach" in (c.get("COACH_TYPE") or "").lower()],
        "warnings": meta.get("warnings", meta.get("errors", [])),
    }


# --------------------------------------------------------------------------------------------
# Prompt
# --------------------------------------------------------------------------------------------

def _num(v: Any, digits: int = 1) -> str:
    if v is None:
        return "n/a"
    if isinstance(v, float) and digits == 0:
        return str(int(round(v)))
    return f"{v:.{digits}f}" if isinstance(v, float) else str(v)


def _pct(v: Any) -> str:
    return "n/a" if v is None else f"{v * 100:.1f}%"


def _unit(v: Any, unit: str) -> str:
    return {"num": _num(v), "pct": _pct(v), "ratio": _num(v, 3)}[unit]


def _rank_text(r: Record) -> str:
    if r["rank"] is None:
        return "n/a"
    return f"{'T-' if r['tied'] else ''}{r['rank']}/{r['of']}"


def _table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(lines)


def _str(v: Any) -> str:
    return "n/a" if v in (None, "") else _num(v, 0) if isinstance(v, float) else str(v)


def build_prompt(packet: Record, guide: str = "", source_run: str = "") -> str:
    """Format a packet into a prompt string an LLM turns into the finished profile."""
    team, rec = packet["team"]["full_name"], packet["record"]
    season, stats = packet["requested_season"], packet["stats_season"]
    baseline, history = packet["baseline_season"], packet["history_season"]
    window = f"{stats} regular season, {rec['gp']} games ({rec['w']}-{rec['l']})"

    rules = [
        "Use only the data in this prompt, plus anything you cite from a live source. Do not fill "
        "gaps from memory: rosters, coaches and schemes change every season.",
        "No fake math: no win probabilities, projected scores or spreads. Describe how the team "
        "plays, and cite the metric, its value and its league rank behind each claim.",
        "Stats describe outcomes, not schemes. A coverage or scheme label (drop, switch, zone, "
        "blitz, etc.) is an inference unless sourced: tag it UNVERIFIED and name the stat "
        "pattern that suggests it. Treat style readings (e.g. 'read-and-react', 'crashes the "
        "glass') as hypotheses: give the supporting metric and one alternative explanation.",
        "Exploitable Weaknesses come from quality metrics, play-type efficiency or personnel, "
        "with their magnitude. A style rank (pace, 3PA share, AST%) is not a weakness by itself. "
        "Every weakness needs a falsifier: the observable that would show it is not real or has "
        "been fixed.",
        "This data cannot establish the closing lineup, shot location (rim vs. corner vs. "
        "above-the-break), coverage type or on/off effects. State those as unknown rather than "
        "inferring them.",
        "Play types record how possessions ended (the final action), not the coverage faced or "
        "everything a pick-and-roll created. Percentile is relative to all teams for that side: "
        "higher is better for both offense and defense (defense: fewer points allowed).",
    ]
    if packet["fallback_reason"]:
        rules.append(f"Every team and player stat below is from {stats} ({packet['fallback_reason']}), "
                     f"while the roster is {packet['roster_season']}. Treat the stats as last "
                     "season's identity, and flag where roster or coaching changes could make it "
                     "obsolete.")
    if (rec["gp"] or 0) < SMALL_SAMPLE_GAMES:
        rules.append(f"Only {rec['gp']} games played: ratings and shooting percentages are weak "
                     "evidence (KBA 02). Lean on volume and shot-share signals"
                     + (f", and compare against the {baseline} baseline columns." if baseline else "."))
    if not packet["roster_available"]:
        rules.append(f"The {season} roster was unavailable at fetch time. Do not assume who is on "
                     "the team; say which conclusions depend on roster confirmation.")

    header = f"# {team} — Tactical Identity ({season})"
    source_line = (f"_Data: {window}; roster {packet['roster_season']}; nba_api baseline stats "
                   f"fetched {packet['fetched_at'][:10]}"
                   + (f"; source run {source_run}" if source_run else "") + "._")
    sections = [
        f"You are writing an NBA team tactical-identity profile for {team} ({season}) for a "
        "betting knowledge base's qualitative, scheme-first reasoning track (Track B).",
        "## Rules\n" + "\n".join(f"{i}. {r}" for i, r in enumerate(rules, 1)),
        "## Output\nReturn only Markdown, in exactly this shape:\n\n"
        f"{header}\n{source_line}\n\n"
        "## Offensive Philosophy\n## Defensive Scheme\n## Key Rotation\n## Exploitable Weaknesses",
    ]
    if guide.strip():
        sections.append("## Interpretation guide\n" + guide.strip())

    metric_headers = ["Metric", f"{stats} value", "League rank", "Type"]
    if baseline:
        metric_headers += [f"{baseline} value", f"{baseline} rank"]
    metric_rows = []
    for m in packet["metrics"]:
        row = [m["label"], _unit(m["value"], m["unit"]), _rank_text(m), m["kind"]]
        if baseline:
            row += [_unit(m["baseline"]["value"], m["unit"]), _rank_text(m["baseline"])]
        metric_rows.append(row)

    data = [f"## Data: {team}", f"Window: {window}.",
            "### Team metrics\nLeague rank: for quality metrics 1 = best (defensive rating rank 1 "
            "= fewest points allowed); for style metrics 1 = highest value.\n\n"
            + _table(metric_headers, metric_rows)]

    for grouping in ("offensive", "defensive"):
        rows = packet["playtypes"][grouping]
        if rows:
            data.append(f"### {grouping.title()} play types (Synergy, {stats}, per game)\n" + _table(
                ["Play type", "Games", "Poss/g", "Share of possessions", "Points/possession",
                 "Percentile (0-1)"],
                [[r["play_type"], _str(r["gp"]), _num(r["poss"]), _pct(r["freq"]),
                  _num(r["ppp"], 2), _num(r["percentile"], 2)] for r in rows]))

    roster_flag = lambda p: "unknown" if p["on_current_roster"] is None else (
        "yes" if p["on_current_roster"] else "NO")
    data.append(
        f"### Players with {packet['team']['abbreviation']} in {stats} (per game)\n"
        f"Top {ROTATION_SIZE} by total minutes, plus every current-roster player with minutes for "
        "the team. Rates are percentages; USG% is the share of team plays used while on court.\n\n"
        + _table(["Player", "GP", "MPG", "PPG", "3PA/g", "USG%", "TS%", "Current roster",
                  f"Top {ROTATION_SIZE} minutes"],
                 [[p["name"], _str(p["gp"]), _num(p["mpg"]), _num(p["ppg"]), _num(p["fg3a"]),
                   _pct(p["usg_pct"]), _pct(p["ts_pct"]), roster_flag(p),
                   "yes" if p["top_minutes"] else "no"] for p in packet["players"]]))

    if packet["roster"]:
        data.append(f"### Roster ({packet['roster_season']})\nA roster listing (including two-way "
                    "contracts) is not a confirmed game rotation.\n\n" + _table(
            ["Player", "#", "Pos", "Height", "Age", "Exp", f"Minutes with team in {stats}"],
            [[p["name"], _str(p["num"]), _str(p["pos"]), _str(p["height"]), _str(p["age"]),
              _str(p["exp"]), "yes" if p["with_team"] else "no"] for p in packet["roster"]]))

        # During a fallback the stats season *is* the history season, so only arrivals need it.
        show = [p for p in packet["roster"] if p["history"]
                and (stats != history or not p["with_team"])]
        if show:
            data.append(
                f"### {history} season totals for roster players (all teams, per game)\nOne row per "
                "player as the source reports it; Team is the source's last team for that season.\n\n"
                + _table(["Player", "Team", "GP", "MPG", "PPG", "3PA/g", "USG%", "TS%"],
                         [[p["name"], _str(h["team"]), _str(h["gp"]), _num(h["mpg"]),
                           _num(h["ppg"]), _num(h["fg3a"]), _pct(h["usg_pct"]), _pct(h["ts_pct"])]
                          for p in show if (h := p["history"])]))
        no_sample = [p["name"] for p in packet["roster"] if not p["history"] and not p["with_team"]]
        if no_sample and packet["history_available"]:
            seasons = " or ".join(sorted({stats, history}))
            data.append(f"No NBA regular-season sample in {seasons}: " + ", ".join(no_sample) + ".")

    if packet["coaches"]:
        data.append("### Coaches\n" + "\n".join(f"- {c['name']} ({c['role']})"
                                                 for c in packet["coaches"]))
    if packet["warnings"]:
        data.append("### Missing or partial data\n" + "\n".join(f"- {w}" for w in packet["warnings"]))

    return "\n\n".join(sections + data) + "\n"


def read_guide() -> str:
    return METRICS_GUIDE.read_text(encoding="utf-8") if METRICS_GUIDE.is_file() else ""


# --------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None, client: Client | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("team", nargs="?", help="Abbreviation, nickname or full name (e.g. BOS).")
    parser.add_argument("--season", help=f"Season label, e.g. 2025-26 (default: {current_season()}).")
    parser.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR,
                        help="Parent folder for run output (default: data/tmp/).")
    parser.add_argument("--from-raw", type=Path, help="Rebuild from a previous run folder, offline.")
    parser.add_argument("--no-playtypes", action="store_true",
                        help="Skip the 20 Synergy play-type requests.")
    parser.add_argument("--stdout", action="store_true", help="Print the prompt to stdout.")
    args = parser.parse_args(argv)
    stamp = f"{datetime.now():%Y%m%d-%H%M%S}"

    if args.from_raw:
        run_dir = args.from_raw
        raw = load_raw(run_dir)
        out_dir = run_dir / f"rebuild-{stamp}"
    elif args.team:
        team = find_team(args.team)
        season = args.season or current_season()
        run_dir = args.raw_dir / f"{team['abbreviation']}_{season}_{stamp}"
        try:
            raw = fetch_raw(client or NbaApiClient(), team, season, run_dir / "raw",
                            playtypes=not args.no_playtypes)
        except FetchError as err:
            raise SystemExit(f"Fetch failed: {err}\nPartial raw data and meta.json: {run_dir}")
        out_dir = run_dir
    else:
        parser.error("give a team, or --from-raw RUN_DIR")

    guide = read_guide()
    packet = build_packet(raw)
    packet["source_run"] = run_dir.name
    packet["guide_sha256"] = hashlib.sha256(guide.encode()).hexdigest()[:12]
    prompt = build_prompt(packet, guide, source_run=run_dir.name)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "packet.json").write_text(json.dumps(packet, indent=2), encoding="utf-8")
    (out_dir / "prompt.md").write_text(prompt, encoding="utf-8")

    if args.stdout:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(prompt)
    else:
        dest = PROFILES_DIR / packet["requested_season"] / f"{packet['slug']}.md"
        print(f"Run folder: {run_dir}")
        print(f"Prompt:     {out_dir / 'prompt.md'}")
        print(f"Save the LLM's profile to: {dest}")
        if packet["fallback_reason"]:
            print(f"Note: stats are from {packet['stats_season']} ({packet['fallback_reason']}).")
        for warning in packet["warnings"]:
            print(f"Warning: {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
