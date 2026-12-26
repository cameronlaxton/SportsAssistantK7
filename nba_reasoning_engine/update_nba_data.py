"""
update_nba_data.py — refresh the NBA data layer that profiles and analyses read.

Run this when asked to "update team profiles" (see NBA-OPERATING-GUIDE.md). It fetches each
league-wide table once from stats.nba.com through ``nba_api`` (~30 requests, no scraping), then
writes, for the season folder ``team_profiles/<season>/``:

  data/<team-slug>.md   the numbers for one team: metrics with league ranks, play types, every
                        rostered player's season and last-10-game lines, departures, next games.
                        Generated; never hand-edit. The written identity lives in <team-slug>.md.
  schedule.md           the next 7 days of games with rest days and back-to-backs.
  CHANGES.md            what moved since the previous update, team by team, so the agent rewrites
                        only the identities that need it.
  archive/<stamp>/      a copy of the season folder as it was before this update.

Raw responses go to ``data/nba/<season>/raw/<stamp>/``; player game logs (read by
nba_game_logs.py, which tags them for the shared prop_research.py) to
``data/nba/<season>/game_logs_<season>.json``.

Data windows: the stats season is the requested one, or the prior one when no team has played a
game yet. While the league's median team has fewer than SMALL_SAMPLE_GAMES games, last season's
team metrics are shown alongside, and last season's game logs are kept for projections.

Usage
-----
    python update_nba_data.py                 # current season
    python update_nba_data.py --season 2025-26
    python update_nba_data.py --no-playtypes  # skip the 20 Synergy requests
    python update_nba_data.py --fetch-only --if-stale
        # unattended refresh (Windows task, no Claude): fetch the raw data and game logs the
        # prediction and grading workers read, write only gitignored files (raw/, game logs,
        # fetch_stamp.json), and skip when today's 9 AM+ ET fetch already exists. state.json,
        # the profile files and CHANGES.md stay as the last full run left them, so the next full
        # run still diffs against it and nothing flagged for an identity review is lost.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import random
import shutil
import statistics
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Protocol
from zoneinfo import ZoneInfo

ENGINE_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ENGINE_ROOT.parent))
from freshness_manifest import refresh_repository, write_nba_manifest

PROFILES_ROOT = ENGINE_ROOT / "team_profiles"
DATA_ROOT = ENGINE_ROOT / "data" / "nba"
EASTERN = ZoneInfo("America/New_York")

REQUEST_PAUSE_S = 0.6  # stats.nba.com throttles bursts; not a documented safe rate
TIMEOUT_S = 60
RETRIES = 2
PLAYTYPE_FAILURE_LIMIT = 2
STAMP_FILE = "fetch_stamp.json"  # written by --fetch-only; shared/daily.py reads it beside state.json
FETCH_LOCK_S = 30 * 60

REGULAR = {"season_type_all_star": "Regular Season"}
TEAM_MEASURES = ("Base", "Advanced", "Four Factors", "Opponent")
PLAY_TYPES = ("Transition", "Isolation", "PRBallHandler", "PRRollman", "Postup",
              "Spotup", "Handoff", "Cut", "OffScreen", "OffRebound")
SMALL_SAMPLE_GAMES = 20
RECENT_GAMES = 10
SCHEDULE_DAYS = 7
DEPARTURE_MPG = 15.0

# Change thresholds for CHANGES.md.
RANK_MOVE = 5           # quality-metric league-rank move worth reporting
MINUTES_MOVE = 5.0      # last-10 MPG change worth reporting
ROTATION_MPG = 20.0     # a roster move involving a player at/above this flags an identity review

Record = dict[str, Any]

# (key, label, owning table, higher_is_better, unit). Each metric is read from exactly one table:
# the tables share column names with different meanings (Opponent's PLUS_MINUS is the negation of
# Base's), so rows are never merged. higher_is_better=None marks a style metric.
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
    """The label switches in October, when camps open and the schedule begins."""
    today = today or date.today()
    return season_label(today.year if today.month >= 10 else today.year - 1)


def previous_season(season: str) -> str:
    return season_label(int(season[:4]) - 1)


def team_slug(full_name: str) -> str:
    return "-".join(full_name.lower().replace(".", "").split())


def nba_teams() -> list[Record]:
    from nba_api.stats.static import teams  # bundled static data, no network call

    return teams.get_teams()


def _now() -> datetime:
    return datetime.now().astimezone()


# --------------------------------------------------------------------------------------------
# Fetch (the only network-dependent stage)
# --------------------------------------------------------------------------------------------

class Client(Protocol):
    def fetch(self, endpoint: str, raw: bool = False, **params: Any) -> dict[str, Any]: ...


class NbaApiClient:
    """The nba_api endpoints used here. Tests substitute a fake with the same fetch()."""

    ENDPOINTS = {
        "team_stats": ("leaguedashteamstats", "LeagueDashTeamStats"),
        "player_stats": ("leaguedashplayerstats", "LeagueDashPlayerStats"),
        "all_players": ("commonallplayers", "CommonAllPlayers"),
        "game_logs": ("playergamelogs", "PlayerGameLogs"),
        "playtypes": ("synergyplaytypes", "SynergyPlayTypes"),
        "schedule": ("scheduleleaguev2", "ScheduleLeagueV2"),
        "team_roster": ("commonteamroster", "CommonTeamRoster"),  # used for its Coaches dataset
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

    def fetch(self, endpoint: str, raw: bool = False, **params: Any) -> dict[str, Any]:
        cls = self._classes[endpoint]
        last: Exception | None = None
        for attempt in range(RETRIES + 1):
            time.sleep(REQUEST_PAUSE_S)
            try:
                result = cls(timeout=TIMEOUT_S, **params)
                return result.get_dict() if raw else result.get_normalized_dict()
            except self._transient as err:
                last = err
                time.sleep(2 ** attempt + random.uniform(0, 0.5))
            except Exception as err:  # nba_api failed to parse an unexpected payload
                raise FetchError(f"{cls.__name__} {params}: malformed response ({err!r})") from err
        raise FetchError(f"{cls.__name__} {params}: failed after {RETRIES + 1} attempts ({last!r})")


def _write_lf(path: Path, text: str) -> None:
    """Write UTF-8 with LF line endings on every OS (Windows text mode would write CRLF,
    and the freshness inventories hash these files byte for byte)."""
    path.write_bytes(text.encode("utf-8"))


def load_raw(season_data: Path, stamp: str) -> dict[str, Any]:
    """The tables of one saved fetch: raw/STAMP/*.json plus the game logs it wrote beside them."""
    raw_dir = season_data / "raw" / stamp
    if not (raw_dir / "meta.json").is_file():
        raise SystemExit(f"No saved fetch at {raw_dir}")
    raw = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in raw_dir.glob("*.json")}
    if raw["meta"].get("status") not in ("complete", "partial"):
        raise SystemExit(f"Saved fetch {stamp} did not complete; re-render refused")
    for p in season_data.glob("game_logs_*.json"):
        raw.setdefault(p.stem, json.loads(p.read_text(encoding="utf-8")))
    latest = season_data / "playtypes_latest.json"
    if latest.is_file() and not any(k.startswith("playtypes_") for k in raw):
        prior = json.loads(latest.read_text(encoding="utf-8"))
        if prior["season"] == raw["meta"]["stats_season"]:
            raw.update({f"playtypes_{g}": prior[g] for g in ("offensive", "defensive")})
    return raw


class RawRecorder:
    """Runs requests through a client, logs each call, and saves each result as it arrives."""

    def __init__(self, client: Client, raw_dir: Path) -> None:
        self.client, self.raw_dir = client, raw_dir
        self.calls: list[Record] = []
        self.data: dict[str, Any] = {}
        raw_dir.mkdir(parents=True, exist_ok=True)

    def save(self, name: str, payload: Any, path: Path | None = None) -> None:
        self.data[name] = payload
        _write_lf(path or self.raw_dir / f"{name}.json", json.dumps(payload))

    def _call(self, endpoint: str, raw: bool, params: Record) -> dict[str, Any]:
        entry: Record = {"endpoint": endpoint, "params": params, "at": _now().isoformat(timespec="seconds")}
        self.calls.append(entry)
        try:
            result = self.client.fetch(endpoint, raw=raw, **params)
        except FetchError as err:
            entry.update(status="error", error=str(err))
            raise
        entry["status"] = "ok"
        return result

    def table(self, name: str, endpoint: str, dataset: str, required: tuple[str, ...],
              path: Path | None = None, **params: Any) -> list[Record]:
        result = self._call(endpoint, False, params)
        entry = self.calls[-1]
        if dataset not in result:
            entry.update(status="error", error=f"response lacks dataset {dataset}")
            raise FetchError(f"{endpoint} {params}: response lacks dataset {dataset}")
        rows = result[dataset]
        absent = [f for f in required if rows and f not in rows[0]]
        if absent:
            entry.update(status="error", error=f"rows lack {absent}")
            raise FetchError(f"{endpoint} {params}: rows lack field(s) {absent}")
        entry.update(status="ok" if rows else "empty", rows=len(rows))
        self.save(name, rows, path)
        return rows

    def document(self, name: str, endpoint: str, **params: Any) -> dict[str, Any]:
        doc = self._call(endpoint, True, params)
        self.save(name, doc)
        return doc


def _team_row(rows: list[Record], team_id: int) -> Record | None:
    return next((r for r in rows if r.get("TEAM_ID") == team_id), None)


def season_started(base_rows: list[Record]) -> bool:
    return any((r.get("GP") or 0) > 0 for r in base_rows)


def _key(measure: str) -> str:
    return measure.lower().replace(" ", "_")


def fetch_all(client: Client, season: str, raw_dir: Path, logs_dir: Path,
              playtypes: bool = True, coach_team_ids: list[int] | None = None) -> dict[str, Any]:
    """Fetch every league-wide table. meta.json is written even on failure (status 'failed')."""
    rec = RawRecorder(client, raw_dir)
    history = previous_season(season)
    meta: Record = {
        "requested_season": season, "stats_season": season, "history_season": history,
        "baseline_season": None, "fallback_reason": None, "status": "failed",
        "fetched_at": _now().isoformat(timespec="seconds"), "warnings": [], "calls": rec.calls,
    }
    regular_logs = {"season_type_nullable": "Regular Season"}

    def league(s: str, measures: tuple[str, ...] = TEAM_MEASURES) -> None:
        for m in measures:
            rec.table(f"league_{_key(m)}_{s}", "team_stats", "LeagueDashTeamStats", ("TEAM_ID", "GP"),
                      season=s, measure_type_detailed_defense=m, per_mode_detailed="PerGame", **REGULAR)

    def players(s: str, measures: tuple[str, ...] = ("Base", "Advanced")) -> None:
        for m in measures:
            rec.table(f"players_{_key(m)}_{s}", "player_stats", "LeagueDashPlayerStats", ("PLAYER_ID",),
                      season=s, measure_type_detailed_defense=m, per_mode_detailed="PerGame", **REGULAR)

    def logs(s: str) -> None:
        logs_dir.mkdir(parents=True, exist_ok=True)
        rec.table(f"game_logs_{s}", "game_logs", "PlayerGameLogs", ("PLAYER_ID", "GAME_DATE"),
                  path=logs_dir / f"game_logs_{s}.json", season_nullable=s, **regular_logs)

    try:
        league(season, ("Base",))
        base = rec.data[f"league_base_{season}"]
        if not season_started(base):
            meta["stats_season"] = history
            meta["fallback_reason"] = (f"no {season} regular-season games found for any team at "
                                       f"{meta['fetched_at']}")
            league(history)
        else:
            league(season, TEAM_MEASURES[1:])
            if statistics.median(r.get("GP") or 0 for r in base) < SMALL_SAMPLE_GAMES:
                meta["baseline_season"] = history
                league(history)
        stats = meta["stats_season"]

        rec.table("all_players", "all_players", "CommonAllPlayers", ("PERSON_ID", "TEAM_ID"),
                  season=season, is_only_current_season=1)
        players(stats)
        logs(stats)
        if stats != history:
            players(history)
            if meta["baseline_season"]:
                logs(history)  # early season: projections need last season's logs too
        else:
            # Preseason: players with no games last season (injury, overseas) show their most
            # recent earlier line instead of a blank row. In-season, `history` already covers it.
            players(previous_season(stats), ("Base",))

        latest = logs_dir / "playtypes_latest.json"
        if playtypes:
            _fetch_playtypes(rec, stats, meta["warnings"])
            latest.parent.mkdir(parents=True, exist_ok=True)
            latest.write_text(json.dumps({"season": stats, "fetched_at": meta["fetched_at"],
                                          **{g: rec.data[f"playtypes_{g}"] for g in ("offensive", "defensive")}}),
                              encoding="utf-8")
        elif latest.is_file():
            # Skipping the requests must not blank the tables: reuse the last fetch, labeled.
            prior = json.loads(latest.read_text(encoding="utf-8"))
            if prior["season"] == stats:
                for g in ("offensive", "defensive"):
                    rec.data[f"playtypes_{g}"] = prior[g]
                meta["playtypes_from"] = prior["fetched_at"]

        rec.document("schedule", "schedule", season=season)

        if coach_team_ids:
            coaches: list[Record] = []
            for tid in coach_team_ids:
                try:
                    rows = rec.table(f"_coaches_{tid}", "team_roster", "Coaches", (), team_id=tid, season=season)
                except FetchError as err:  # optional: a missing staff list never fails the update
                    meta["warnings"].append(f"coaches for team {tid}: unavailable ({err})")
                    continue
                coaches += [{**r, "TEAM_ID": tid} for r in rows]
            rec.save("coaches", coaches)
            for name in [n for n in rec.data if n.startswith("_coaches_")]:
                del rec.data[name]
                (rec.raw_dir / f"{name}.json").unlink(missing_ok=True)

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
                got = rec.table(f"_pt_{grouping}_{play_type}", "playtypes", "SynergyPlayType",
                                ("TEAM_ID", "PLAY_TYPE"), season=season, play_type_nullable=play_type,
                                type_grouping_nullable=grouping, player_or_team_abbreviation="T",
                                per_mode_simple="PerGame", **REGULAR)
                failures = 0
            except FetchError as err:
                failures += 1
                warnings.append(f"{grouping} {play_type}: unavailable ({err})")
                continue
            rows += [r for r in got if str(r.get("TYPE_GROUPING", grouping)).lower() == grouping]
        rec.save(f"playtypes_{grouping}", rows)
    for name in [n for n in rec.data if n.startswith("_pt_")]:  # keep only the combined tables
        del rec.data[name]
        (rec.raw_dir / f"{name}.json").unlink(missing_ok=True)


# --------------------------------------------------------------------------------------------
# Distill (pure; no network)
# --------------------------------------------------------------------------------------------

def _metric_value(row: Record | None, key: str) -> float | None:
    if row is None:
        return None
    if key in DERIVED:
        num, den = (row.get(c) for c in DERIVED[key])
        return num / den if num is not None and den else None
    return row.get(key)


def _rank(rows_by_team: dict[int, Record], team_id: int, key: str,
          higher_is_better: bool | None) -> Record:
    values = {tid: v for tid, row in rows_by_team.items() if (v := _metric_value(row, key)) is not None}
    out: Record = {"value": values.get(team_id), "rank": None, "tied": False, "of": len(values)}
    if team_id in values:
        mine = values[team_id]
        descending = higher_is_better is not False
        out["rank"] = 1 + sum(1 for v in values.values() if (v > mine if descending else v < mine))
        out["tied"] = sum(1 for v in values.values() if v == mine) > 1
    return out


def _tables(raw: dict[str, Any], season: str | None) -> dict[str, dict[int, Record]]:
    if not season:
        return {}
    return {m: {r["TEAM_ID"]: r for r in raw.get(f"league_{_key(m)}_{season}", [])} for m in TEAM_MEASURES}


def _game_minutes(v: Any) -> float:
    """PlayerGameLogs reports MIN as a float; older payloads used 'MM:SS'."""
    if isinstance(v, str) and ":" in v:
        m, s = v.split(":", 1)
        return int(m) + int(s) / 60
    return float(v or 0)


def logged_teams(logs: list[Record]) -> dict[int, list[str]]:
    """Each player's teams this season in game-log order (a trade changes the team per game,
    while the season dashboard reports only one abbreviation)."""
    out: dict[int, list[str]] = {}
    for g in sorted(logs, key=lambda g: g["GAME_DATE"]):
        team = g.get("TEAM_ABBREVIATION")
        if team and team not in out.setdefault(g["PLAYER_ID"], []):
            out[g["PLAYER_ID"]].append(team)
    return out


def recent_lines(logs: list[Record], n: int = RECENT_GAMES) -> dict[int, Record]:
    """Each player's last n games (any team): averages, plus the window it covers."""
    by_player: dict[int, list[Record]] = {}
    for g in logs:
        by_player.setdefault(g["PLAYER_ID"], []).append(g)
    out = {}
    for pid, games in by_player.items():
        last = sorted(games, key=lambda g: g["GAME_DATE"], reverse=True)[:n]
        k = len(last)
        avg = lambda col: sum(float(g.get(col) or 0) for g in last) / k
        out[pid] = {"games": k, "mpg": sum(_game_minutes(g.get("MIN")) for g in last) / k,
                    "ppg": avg("PTS"), "rpg": avg("REB"), "apg": avg("AST"), "fg3m": avg("FG3M"),
                    "teams": sorted({g.get("TEAM_ABBREVIATION") for g in last}),
                    "from": last[-1]["GAME_DATE"][:10], "to": last[0]["GAME_DATE"][:10]}
    return out


def parse_schedule(doc: dict[str, Any]) -> list[Record]:
    games = []
    for day in doc.get("leagueSchedule", {}).get("gameDates", []):
        for g in day.get("games", []):
            if not str(g.get("gameId", "")).startswith("002"):  # regular season only
                continue
            tip = datetime.fromisoformat(g["gameDateTimeUTC"].replace("Z", "+00:00"))
            games.append({"game_id": g["gameId"], "tip_utc": tip, "date": tip.astimezone(EASTERN).date(),
                          "home": g["homeTeam"]["teamTricode"], "away": g["awayTeam"]["teamTricode"],
                          "arena": g.get("arenaName"), "city": g.get("arenaCity"),
                          "status": g.get("gameStatusText", "")})
    return sorted(games, key=lambda g: g["tip_utc"])


def rest_days(schedule: list[Record]) -> dict[str, Record]:
    """game_id + team -> days of rest before that game (None for a team's first game)."""
    last_played: dict[str, date] = {}
    out: dict[str, Record] = {}
    for g in schedule:
        for team in (g["away"], g["home"]):
            prev = last_played.get(team)
            out[f"{g['game_id']}:{team}"] = None if prev is None else (g["date"] - prev).days - 1
            last_played[team] = g["date"]
    return out


def play_share(row: Record) -> float | None:
    """Share of possessions. Synergy sometimes sends 0 for a play type the team did run: that is missing, not zero."""
    share = row.get("POSS_PCT")
    return None if not share and row.get("POSS") else share


def build_league(raw: dict[str, Any], teams: list[Record], today: date) -> Record:
    """Everything the writers need, keyed by team abbreviation."""
    meta = raw["meta"]
    stats, baseline, history = meta["stats_season"], meta.get("baseline_season"), meta["history_season"]
    tables, base_tables = _tables(raw, stats), _tables(raw, baseline)
    p_base = {p["PLAYER_ID"]: p for p in raw.get(f"players_base_{stats}", [])}
    p_adv = {p["PLAYER_ID"]: p for p in raw.get(f"players_advanced_{stats}", [])}
    h_base = {p["PLAYER_ID"]: p for p in raw.get(f"players_base_{history}", [])} if history != stats else p_base
    earlier_season = previous_season(stats)
    earlier = {p["PLAYER_ID"]: p for p in raw.get(f"players_base_{earlier_season}", [])}
    recent = recent_lines(raw.get(f"game_logs_{stats}", []))
    season_teams = logged_teams(raw.get(f"game_logs_{stats}", []))
    schedule = parse_schedule(raw.get("schedule", {}))
    rest = rest_days(schedule)
    horizon = today + timedelta(days=SCHEDULE_DAYS)
    ahead = [g for g in schedule if g["date"] >= today]

    league: Record = {"meta": meta, "teams": {}, "schedule": [g for g in ahead if g["date"] < horizon],
                      "rest": rest, "next_game_date": ahead[0]["date"] if ahead else None,
                      "earlier_season": earlier_season}
    for t in teams:
        tid, abbr = t["id"], t["abbreviation"]
        base_row = tables.get("Base", {}).get(tid)
        metrics = []
        for key, label, measure, hib, unit in TEAM_METRICS:
            m = {"key": key, "label": label, "unit": unit, "kind": "style" if hib is None else "quality",
                 **_rank(tables.get(measure, {}), tid, key, hib)}
            if base_tables:
                m["baseline"] = _rank(base_tables.get(measure, {}), tid, key, hib)
            metrics.append(m)

        roster_rows = [p for p in raw.get("all_players", []) if p.get("TEAM_ID") == tid]
        roster_ids = {p["PERSON_ID"] for p in roster_rows}
        players = []
        for p in roster_rows:
            pid = p["PERSON_ID"]
            s = p_base.get(pid)
            players.append({
                "id": pid, "name": p.get("DISPLAY_FIRST_LAST"),
                "season": None if s is None else {
                    "team": s.get("TEAM_ABBREVIATION"), "logged_teams": season_teams.get(pid, []),
                    "gp": s.get("GP"), "mpg": s.get("MIN"),
                    "ppg": s.get("PTS"), "rpg": s.get("REB"), "apg": s.get("AST"),
                    "fg3m": s.get("FG3M"), "fg3a": s.get("FG3A"),
                    "usg_pct": p_adv.get(pid, {}).get("USG_PCT"), "ts_pct": p_adv.get(pid, {}).get("TS_PCT")},
                "earlier": None if s is not None or pid not in earlier else {
                    "team": earlier[pid].get("TEAM_ABBREVIATION"), "gp": earlier[pid].get("GP"),
                    "mpg": earlier[pid].get("MIN"), "ppg": earlier[pid].get("PTS")},
                "recent": recent.get(pid),
            })
        players.sort(key=lambda p: -((p["season"] or {}).get("mpg") or 0) * ((p["season"] or {}).get("gp") or 0))
        departed = [{"name": s.get("PLAYER_NAME"), "gp": s.get("GP"), "mpg": s.get("MIN"), "ppg": s.get("PTS")}
                    for pid, s in h_base.items()
                    if s.get("TEAM_ID") == tid and pid not in roster_ids and (s.get("MIN") or 0) >= DEPARTURE_MPG]

        upcoming = [g for g in schedule if abbr in (g["home"], g["away"]) and g["date"] >= today][:3]
        staff = sorted((c for c in raw.get("coaches", []) if c.get("TEAM_ID") == tid),
                       key=lambda c: (c.get("IS_ASSISTANT") or 0, c.get("SORT_SEQUENCE") or 99))
        league["teams"][abbr] = {
            "team": t, "slug": team_slug(t["full_name"]),
            "coaches": [{"name": c.get("COACH_NAME"), "role": c.get("COACH_TYPE")} for c in staff
                        if "coach" in (c.get("COACH_TYPE") or "").lower()],
            "record": None if base_row is None else {"gp": base_row.get("GP"), "w": base_row.get("W"),
                                                     "l": base_row.get("L")},
            "metrics": metrics,
            "playtypes": {g: sorted(({"play_type": r.get("PLAY_TYPE"), "gp": r.get("GP"), "poss": r.get("POSS"),
                                      "freq": play_share(r), "ppp": r.get("PPP"),
                                      "percentile": r.get("PERCENTILE")}
                                     for r in raw.get(f"playtypes_{g}", []) if r.get("TEAM_ID") == tid),
                                    key=lambda e: (-(e["poss"] or 0), -(e["freq"] or 0)))
                          for g in ("offensive", "defensive")},
            "players": players, "departed": departed,
            "upcoming": [{**g, "rest": rest.get(f"{g['game_id']}:{abbr}")} for g in upcoming],
        }
    return league


# --------------------------------------------------------------------------------------------
# Changes since the previous update
# --------------------------------------------------------------------------------------------

def snapshot(league: Record) -> Record:
    """The small per-team state the next update diffs against."""
    return {abbr: {
        "gp": (t["record"] or {}).get("gp"),
        "head_coach": next((c["name"] for c in t["coaches"] if c["role"] == "Head Coach"), None),
        "roster": {str(p["id"]): p["name"] for p in t["players"]},
        "ranks": {m["key"]: m["rank"] for m in t["metrics"] if m["kind"] == "quality"},
        "recent_mpg": {str(p["id"]): round(p["recent"]["mpg"], 1) for p in t["players"] if p["recent"]},
        "season_mpg": {str(p["id"]): (p["season"] or {}).get("mpg") for p in t["players"]},
    } for abbr, t in league["teams"].items()}


def diff(prev: Record | None, new: Record, labels: dict[str, str]) -> dict[str, Record]:
    """Per team: change lines, and whether the written identity should be reviewed."""
    out = {}
    for abbr, now in new.items():
        before = (prev or {}).get(abbr)
        if before is None:
            out[abbr] = {"lines": ["first update: write the identity profile"], "review": True}
            continue
        lines, review = [], False
        if now["gp"] != before["gp"]:
            lines.append(f"games played {before['gp']} -> {now['gp']}")
        if now.get("head_coach") and before.get("head_coach") and now["head_coach"] != before["head_coach"]:
            lines.append(f"head coach {before['head_coach']} -> {now['head_coach']}")
            review = True
        added = {k: v for k, v in now["roster"].items() if k not in before["roster"]}
        removed = {k: v for k, v in before["roster"].items() if k not in now["roster"]}
        for pid, name in added.items():
            lines.append(f"added {name}")
            review |= (now["season_mpg"].get(pid) or 0) >= ROTATION_MPG
        for pid, name in removed.items():
            lines.append(f"removed {name}")
            review |= (before["season_mpg"].get(pid) or 0) >= ROTATION_MPG
        moves = []
        for key, rank in now["ranks"].items():
            old = before["ranks"].get(key)
            if rank and old and abs(rank - old) >= RANK_MOVE:
                moves.append(f"{labels.get(key, key)} {old} -> {rank}")
        if moves:
            lines.append("rank moves: " + "; ".join(moves))
            review |= len(moves) >= 3
        for pid, mpg in now["recent_mpg"].items():
            old = before["recent_mpg"].get(pid)
            if old is not None and abs(mpg - old) >= MINUTES_MOVE:
                lines.append(f"{now['roster'].get(pid, pid)} last-{RECENT_GAMES} MPG {old} -> {mpg}")
                review = True
        out[abbr] = {"lines": lines or ["no material change"], "review": review}
    return out


# --------------------------------------------------------------------------------------------
# Writers
# --------------------------------------------------------------------------------------------

def _num(v: Any, digits: int = 1) -> str:
    if v is None:
        return "n/a"
    return f"{v:.{digits}f}" if isinstance(v, float) else str(v)


def _pct(v: Any) -> str:
    return "n/a" if v is None else f"{v * 100:.1f}%"


def _unit(v: Any, unit: str) -> str:
    return {"num": _num(v), "pct": _pct(v), "ratio": _num(v, 3)}[unit]


def _rank_text(r: Record) -> str:
    return "n/a" if r["rank"] is None else f"{'T-' if r['tied'] else ''}{r['rank']}/{r['of']}"


def _table(headers: list[str], rows: list[list[str]]) -> str:
    return "\n".join(["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
                     + ["| " + " | ".join(r) + " |" for r in rows])


def _rest_text(rest: int | None) -> str:
    if rest is None:
        return "season opener"
    return "back-to-back" if rest == 0 else f"{rest} day{'s' if rest != 1 else ''} rest"


def _tip(g: Record) -> str:
    return g["tip_utc"].astimezone(EASTERN).strftime("%a %b %d, %I:%M %p ET").replace(" 0", " ")


def render_team(league: Record, abbr: str) -> str:
    t, meta = league["teams"][abbr], league["meta"]
    stats, baseline = meta["stats_season"], meta.get("baseline_season")
    rec = t["record"]
    window = f"{stats} regular season" + (f", {rec['gp']} games ({rec['w']}-{rec['l']})" if rec else "")
    out = [f"# {t['team']['full_name']} — data ({meta['requested_season']})",
           f"_Generated by update_nba_data.py from nba_api, fetched {meta['fetched_at']}. Do not edit; "
           f"the written identity is `../{t['slug']}.md`._",
           f"**Stats window:** {window}."]
    if meta.get("fallback_reason"):
        out.append(f"**Note:** stats are from {stats} ({meta['fallback_reason']}). Treat them as last "
                   "season's identity; check the roster and departures below.")
    if t["coaches"]:
        out.append(f"**Coaching staff ({meta['requested_season']}, nba_api):** "
                   + "; ".join(f"{c['name']} ({c['role']})" for c in t["coaches"]))

    headers = ["Metric", f"{stats} value", "League rank", "Type"] + (
        [f"{baseline} value", f"{baseline} rank"] if baseline else [])
    rows = []
    for m in t["metrics"]:
        row = [m["label"], _unit(m["value"], m["unit"]), _rank_text(m), m["kind"]]
        if baseline:
            row += [_unit(m["baseline"]["value"], m["unit"]), _rank_text(m["baseline"])]
        rows.append(row)
    out.append("## Team metrics\nRank 1 = best for quality metrics (defensive rating 1 = fewest allowed); "
               "1 = highest for style metrics.\n\n" + _table(headers, rows))

    carried = f", carried over from the fetch of {meta['playtypes_from']}" if meta.get("playtypes_from") else ""
    for g in ("offensive", "defensive"):
        if t["playtypes"][g]:
            out.append(f"## {g.title()} play types (Synergy, {stats}, per game{carried})\n"
                       "How possessions ended, not the coverage faced. Percentile: higher is better for this team.\n\n"
                       + _table(["Play type", "Games", "Poss/g", "Share", "Pts/poss", "Percentile"],
                                [[r["play_type"], _num(r["gp"]), _num(r["poss"]), _pct(r["freq"]),
                                  _num(r["ppp"], 2), _num(r["percentile"], 2)] for r in t["playtypes"][g]]))

    prow, absent = [], []
    for p in t["players"]:
        s, r = p["season"], p["recent"]
        if s is None:
            absent.append(p)
            continue
        elsewhere = [x for x in s.get("logged_teams") or [s.get("team")] if x != abbr]
        team_note = f" ({', '.join(elsewhere)})" if elsewhere else ""
        prow.append([p["name"] + team_note, _num(s.get("gp")), _num(s.get("mpg")), _num(s.get("ppg")),
                     _num(s.get("rpg")), _num(s.get("apg")), f"{_num(s.get('fg3m'))}/{_num(s.get('fg3a'))}",
                     _pct(s.get("usg_pct")), _pct(s.get("ts_pct")),
                     "n/a" if not r else f"{_num(r['mpg'])} / {_num(r['ppg'])} / {_num(r['rpg'])} / "
                                         f"{_num(r['apg'])} / {_num(r['fg3m'])}"])
    out.append(f"## Roster and player lines\nSeason columns are {stats} per game; a team in brackets means some or all "
               f"of the player's {stats} numbers came with that team (from the game logs). Last {RECENT_GAMES} = MIN / PTS / "
               "REB / AST / 3PM over the player's most recent games, any team. A roster listing is not a "
               "confirmed rotation.\n\n"
               + _table(["Player", "GP", "MPG", "PPG", "RPG", "APG", "3PM/3PA", "USG%", "TS%",
                         f"Last {RECENT_GAMES}"], prow))
    if absent:
        earlier = league["earlier_season"]
        lines = []
        for p in absent:
            e = p["earlier"]
            lines.append(f"- {p['name']}: " + (
                f"{earlier} with {e['team']}: {e['gp']} GP, {_num(e['mpg'])} MPG, {_num(e['ppg'])} PPG"
                if e else f"no NBA regular-season games in {earlier} or {stats} (rookie, two-way, "
                          "overseas or long injury; check before assuming a role)"))
        out.append(f"## No {stats} games\nRostered players with no {stats} regular-season games. Find out why "
                   "(injury, rookie, signing) before treating any of them as part of the rotation.\n\n"
                   + "\n".join(lines))
    if t["departed"]:
        out.append(f"## Departed since {stats} (≥{DEPARTURE_MPG:.0f} MPG with the team)\n"
                   + "\n".join(f"- {d['name']}: {d['gp']} GP, {_num(d['mpg'])} MPG, {_num(d['ppg'])} PPG"
                               for d in t["departed"]))
    if t["upcoming"]:
        out.append("## Next games\n" + "\n".join(
            f"- {_tip(g)}: {'vs ' + g['away'] if g['home'] == abbr else 'at ' + g['home']} ({_rest_text(g['rest'])})"
            for g in t["upcoming"]))
    return "\n\n".join(out) + "\n"


def render_schedule(league: Record, today: date) -> str:
    lines = [f"# NBA schedule, {today.isoformat()} + {SCHEDULE_DAYS} days",
             f"_Generated by update_nba_data.py, fetched {league['meta']['fetched_at']}. Times ET._"]
    current = None
    for g in league["schedule"]:
        if g["date"] != current:
            current = g["date"]
            lines.append(f"\n## {current.strftime('%A %b %d').replace(' 0', ' ')}")
        rest = league["rest"]
        lines.append(f"- {g['away']} at {g['home']}, {_tip(g).split(', ')[1]} — "
                     f"{g['away']}: {_rest_text(rest.get(g['game_id'] + ':' + g['away']))}; "
                     f"{g['home']}: {_rest_text(rest.get(g['game_id'] + ':' + g['home']))}")
    if current is None:
        nxt = league.get("next_game_date")
        lines.append("\nNo regular-season games in this window." +
                     (f" Next regular-season game: {nxt.strftime('%A %b %d, %Y').replace(' 0', ' ')}." if nxt else ""))
    return "\n".join(lines) + "\n"


def render_changes(league: Record, changes: dict[str, Record], previous_at: str | None) -> str:
    since = f"since the update of {previous_at}" if previous_at else "(first update)"
    review = sorted(a for a, c in changes.items() if c["review"])
    out = [f"# Changes {since}",
           f"_Generated by update_nba_data.py, fetched {league['meta']['fetched_at']}._",
           "**Identity review suggested:** " + (", ".join(review) if review else "none"),
           "Review means: re-read `data/<team>.md` and rewrite the parts of `<team>.md` these changes "
           "contradict (NBA-OPERATING-GUIDE.md §2). Otherwise leave the identity alone."]
    for abbr in sorted(changes):
        c = changes[abbr]
        out.append(f"## {abbr}{' — review' if c['review'] else ''}\n" + "\n".join(f"- {l}" for l in c["lines"]))
    if league["meta"].get("warnings"):
        out.append("## Fetch warnings\n" + "\n".join(f"- {w}" for w in league["meta"]["warnings"]))
    return "\n\n".join(out) + "\n"


def write_outputs(league: Record, season_dir: Path, state_path: Path, today: date, stamp: str) -> Path | None:
    """Archive the current season folder, then write data files, schedule and changes."""
    archive = None
    if season_dir.exists() and any(p.name != "archive" for p in season_dir.iterdir()):
        archive = season_dir / "archive" / stamp
        archive.mkdir(parents=True)
        for item in season_dir.iterdir():
            if item.name != "archive":
                (shutil.copytree if item.is_dir() else shutil.copy2)(item, archive / item.name)

    prev = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else None
    new = snapshot(league)
    labels = {key: label for key, label, *_ in TEAM_METRICS}
    changes = diff(prev and prev["teams"], new, labels)
    for abbr, t in league["teams"].items():
        if not (season_dir / f"{t['slug']}.md").is_file() and not changes[abbr]["review"]:
            changes[abbr] = {"lines": changes[abbr]["lines"] + ["no written identity yet"], "review": True}

    data_dir = season_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for abbr, t in league["teams"].items():
        _write_lf(data_dir / f"{t['slug']}.md", render_team(league, abbr))
    _write_lf(season_dir / "schedule.md", render_schedule(league, today))
    _write_lf(season_dir / "CHANGES.md", render_changes(league, changes, prev and prev["fetched_at"]))

    state_path.parent.mkdir(parents=True, exist_ok=True)
    meta = league["meta"]
    _write_lf(state_path, json.dumps({
        "schema_version": 2, "fetched_at": meta["fetched_at"],
        "requested_season": meta["requested_season"], "stats_season": meta["stats_season"],
        "baseline_season": meta.get("baseline_season"),
        "history_season": meta.get("history_season"),
        "fallback_reason": meta.get("fallback_reason"), "warnings": meta.get("warnings", []),
        "teams": new,
    }))
    write_nba_manifest(season_dir, state_path)
    return archive


# --------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------

def fresh_today(season_data: Path, at: datetime) -> bool:
    """True when state.json or the fetch stamp holds a fetch from today (ET), 9 AM or later.
    This mirrors the readiness check in shared/daily.py."""
    for name in ("state.json", STAMP_FILE):
        try:
            stamp = datetime.fromisoformat(json.loads((season_data / name).read_text(encoding="utf-8"))["fetched_at"])
        except (OSError, ValueError, KeyError):
            continue
        local = stamp.astimezone(EASTERN)
        if stamp.tzinfo and local.date() == at.astimezone(EASTERN).date() and local.hour >= 9 and stamp <= at:
            return True
    return False


def fetch_only(client: Client | None, teams: list[Record] | None, season: str, season_data: Path,
               args: argparse.Namespace) -> int:
    """Unattended fetch: raw tables and game logs only, no tracked files, no state.json."""
    season_data.mkdir(parents=True, exist_ok=True)
    log = season_data / "fetch_only.log"

    def note(text: str) -> None:
        with log.open("a", encoding="utf-8") as f:
            print(f"{_now().isoformat(timespec='seconds')} {text}", file=f)
        print(text)

    if args.if_stale and fresh_today(season_data, _now()):
        note("fresh: today's fetch already exists, nothing to do")
        return 0
    lock = season_data / "fetch.lock"
    try:
        if lock.exists() and time.time() - lock.stat().st_mtime > FETCH_LOCK_S:
            lock.unlink()  # a crashed run; never block tomorrow's fetch
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        note("busy: another fetch holds the lock")
        return 0
    try:
        stamp = f"{_now():%Y%m%d-%H%M%S}"
        teams = teams or nba_teams()
        try:
            raw = fetch_all(client or NbaApiClient(), season, season_data / "raw" / stamp, season_data,
                            playtypes=not args.no_playtypes,
                            coach_team_ids=None if args.no_coaches else [t["id"] for t in teams])
        except FetchError as err:
            note(f"FAILED: {err}")
            return 1
        meta = raw["meta"]
        _write_lf(season_data / STAMP_FILE, json.dumps({
            "fetched_at": meta["fetched_at"], "stats_season": meta["stats_season"],
            "requested_season": meta["requested_season"], "raw_stamp": stamp, "status": meta["status"]}))
        note(f"ok: fetched {meta['fetched_at']} stats {meta['stats_season']} raw/{stamp}")
        return 0
    finally:
        lock.unlink(missing_ok=True)


def main(argv: list[str] | None = None, client: Client | None = None, teams: list[Record] | None = None,
         profiles_root: Path = PROFILES_ROOT, data_root: Path = DATA_ROOT, today: date | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--season", help=f"Season label, e.g. 2025-26 (default: {current_season()}).")
    parser.add_argument("--no-playtypes", action="store_true", help="Skip the 20 Synergy play-type requests.")
    parser.add_argument("--no-coaches", action="store_true", help="Skip the 30 coaching-staff requests.")
    parser.add_argument("--fetch-only", action="store_true",
                        help="Fetch raw data and game logs only; write no profile files and leave state.json alone.")
    parser.add_argument("--if-stale", action="store_true",
                        help="With --fetch-only: do nothing when a fetch from today (9 AM ET or later) exists.")
    parser.add_argument("--rerender", metavar="STAMP",
                        help="Fetch nothing: rebuild data/<team>.md from the saved raw/STAMP fetch "
                             "(after a rendering fix). Schedule, CHANGES.md and state.json are left alone.")
    args = parser.parse_args(argv)

    today = today or date.today()
    season = args.season or current_season(today)
    stamp = f"{_now():%Y%m%d-%H%M%S}"
    season_data = data_root / season
    if args.fetch_only:
        return fetch_only(client, teams, season, season_data, args)
    if args.if_stale:
        parser.error("--if-stale needs --fetch-only")
    teams = teams or nba_teams()
    if args.rerender:
        raw = load_raw(season_data, args.rerender)
        fetched = datetime.fromisoformat(raw["meta"]["fetched_at"]).astimezone(EASTERN).date()
        league = build_league(raw, teams, fetched)
        data_dir = profiles_root / season / "data"
        for abbr, t in league["teams"].items():
            _write_lf(data_dir / f"{t['slug']}.md", render_team(league, abbr))
        write_nba_manifest(profiles_root / season, season_data / "state.json")
        if profiles_root.resolve() == PROFILES_ROOT.resolve() and data_root.resolve() == DATA_ROOT.resolve():
            refresh_repository(ENGINE_ROOT.parent)
        print(f"Re-rendered {len(league['teams'])} team data files from raw/{args.rerender}")
        return 0
    try:
        raw = fetch_all(client or NbaApiClient(), season, season_data / "raw" / stamp, season_data,
                        playtypes=not args.no_playtypes,
                        coach_team_ids=None if args.no_coaches else [t["id"] for t in teams])
    except FetchError as err:
        raise SystemExit(f"Fetch failed: {err}\nNothing was overwritten. Raw data so far: {season_data / 'raw' / stamp}")

    league = build_league(raw, teams, today)
    season_dir = profiles_root / season
    archive = write_outputs(league, season_dir, season_data / "state.json", today, stamp)
    if profiles_root.resolve() == PROFILES_ROOT.resolve() and data_root.resolve() == DATA_ROOT.resolve():
        refresh_repository(ENGINE_ROOT.parent)

    meta = league["meta"]
    print(f"Updated {len(league['teams'])} teams in {season_dir}")
    if archive:
        print(f"Previous version archived to {archive}")
    if meta["fallback_reason"]:
        print(f"Note: stats are from {meta['stats_season']} ({meta['fallback_reason']}).")
    print(f"Next: read {season_dir / 'CHANGES.md'} and update the identities it flags.")
    for w in meta["warnings"]:
        print(f"Warning: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
