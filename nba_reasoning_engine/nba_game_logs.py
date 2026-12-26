"""Per-player NBA game logs with situational tags, from the data update_nba_data.py wrote.

The NBA counterpart of nfl_prediction_engine/nfl_game_logs.py: both write the same JSON, and
both feed the shared, sport-agnostic shared/prop_research.py (performance vs the line,
situational splits, volume x rate projection with --volume-stat minutes).

    python nba_game_logs.py --player "Pascal Siakam" --teammate "Tyrese Haliburton" \\
        --next-date 2026-12-16 --output research/<slate>/nba_logs.json
    python ../shared/prop_research.py --logs research/<slate>/nba_logs.json --player Siakam \\
        --stat points --line 21.5 --suggested --volume-stat minutes

Context tags per game: team, opponent, venue (home/away/neutral), result, team_points,
opponent_points, result_margin, rest_days, rest (back-to-back / 1 day / 2+ days),
back_to_back, national_tv and tip_et (when the game is in a downloaded league schedule),
weekday, plus `with:<teammate>` for each --teammate (None when the teammate was not on that
team that season) and any --tag-dates label (e.g. a sourced list of national-TV dates for a
season whose schedule is not on disk).

--players-file adds one name a line (e.g. both rosters from `shared/prop_lab.py selectors`).

A team game with no log row for the player (DNP, inactive, injured) is listed under `gaps`
with its season, never added as a zero. Short-minute games (injury exits, blowouts) stay in: they settled.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import unicodedata

TOOL_VERSION = "1.0.0"
ENGINE_ROOT = Path(__file__).resolve().parent
DATA_ROOT = ENGINE_ROOT / "data" / "nba"
GAP_REASON = "no game-log row: did not play (DNP, inactive or injured); not a zero result"
STATS = {"points": ("PTS",), "rebounds": ("REB",), "assists": ("AST",), "threes": ("FG3M",),
         "steals": ("STL",), "blocks": ("BLK",), "turnovers": ("TOV",), "fgm": ("FGM",),
         "fga": ("FGA",), "fg3a": ("FG3A",), "ftm": ("FTM",), "fta": ("FTA",), "oreb": ("OREB",),
         "dreb": ("DREB",), "pra": ("PTS", "REB", "AST"), "pr": ("PTS", "REB"),
         "pa": ("PTS", "AST"), "ra": ("REB", "AST"), "stocks": ("STL", "BLK"),
         "plus_minus": ("PLUS_MINUS",), "double_double": ("DD2",), "triple_double": ("TD3",)}


def season_now(today: date | None = None) -> str:
    today = today or date.today()
    y = today.year if today.month >= 10 else today.year - 1
    return f"{y}-{(y + 1) % 100:02d}"


def minutes(value) -> float:
    if isinstance(value, str) and ":" in value:
        m, s = value.split(":", 1)
        return int(m) + int(s) / 60
    return float(value or 0)


def _eastern(dt: datetime) -> datetime:
    """US Eastern wall time for a UTC datetime (DST: second Sunday Mar to first Sunday Nov)."""
    def nth_sunday(year, month, n):
        first = date(year, month, 1)
        return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))
    d = dt.date()
    dst = nth_sunday(d.year, 3, 2) <= d < nth_sunday(d.year, 11, 1)
    return (dt + timedelta(hours=-4 if dst else -5)).replace(tzinfo=None)


def rest_bucket(days):
    return None if days is None else "back-to-back" if days == 0 else "1 day" if days == 1 else "2+ days"


# --------------------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------------------

def load_logs(season_dir: Path) -> dict[str, list[dict]]:
    files = sorted(season_dir.glob("game_logs_*.json"))
    if not files:
        raise SystemExit(f"error: no game logs under {season_dir}; run update_nba_data.py first")
    return {f.stem.removeprefix("game_logs_"): json.loads(f.read_text(encoding="utf-8")) for f in files}


def load_schedules(data_root: Path) -> dict[str, dict]:
    """gameId -> tip time, national TV and neutral-site flags, from every downloaded schedule."""
    out = {}
    for path in sorted(data_root.glob("*/raw/*/schedule.json")):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for day in doc.get("leagueSchedule", {}).get("gameDates", []):
            for g in day.get("games", []):
                if not g.get("gameDateTimeUTC"):
                    continue
                try:
                    tip = datetime.fromisoformat(g["gameDateTimeUTC"].replace("Z", "+00:00"))
                    home = g["homeTeam"]["teamTricode"]
                    away = g["awayTeam"]["teamTricode"]
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
                national = (g.get("broadcasters") or {}).get("nationalBroadcasters")
                out[str(g["gameId"])] = dict(
                    tip_utc=tip, national_tv=None if national is None else bool(national),
                    neutral=bool(g.get("isNeutral")), home=home,
                    away=away, source=path.as_posix(), espn=path.parent.name == "espn")
    return out


def _games_on(schedules, day, espn):
    """Use one provider for the Eastern date. Keep both sets of IDs for historical box scores."""
    games = [(gid, s) for gid, s in schedules.items() if _eastern(s["tip_utc"]).date().isoformat() == day]
    return [(gid, s) for gid, s in games if s.get("espn", False) == espn] or games


def espn_source(season_dir: Path, files) -> dict | None:
    """espn_source.json from fetch_espn_game_logs.py, only while the log files are still the
    ones it wrote (update_nba_data.py rewrites them; then the file no longer describes them)."""
    try:
        doc = json.loads((season_dir / "espn_source.json").read_text(encoding="utf-8"))
        if not doc.get("seasons"):
            return None
        written = {s["log_file"]: s["log_sha256"] for s in doc["seasons"]}
        for f in files:
            if hashlib.sha256(f.read_bytes()).hexdigest() != written.get(f.name):
                return None
        return doc
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _fetched_at(season_dir: Path, files, source) -> str:
    if source:
        try:
            return datetime.fromisoformat(source["fetched_at"]).isoformat()
        except (ValueError, KeyError, TypeError):
            pass
    state = season_dir / "state.json"
    if state.exists():
        try:
            value = json.loads(state.read_text(encoding="utf-8")).get("fetched_at")
            if value:
                return datetime.fromisoformat(value).isoformat()
        except (OSError, ValueError):
            pass
    newest = max(f.stat().st_mtime for f in files)
    return datetime.fromtimestamp(newest, timezone.utc).isoformat()


def source_labels(season_dir: Path, files) -> dict:
    return _source_labels(files, espn_source(season_dir, files))


def _source_labels(files, source) -> dict:
    names = ", ".join(f.name for f in files)
    if source:
        latest = max(s["latest_game_date"] for s in source["seasons"])
        return dict(source_ref=f"{source['source']} ({names}) written by fetch_espn_game_logs.py; "
                               f"latest game {latest}; ESPN ids, whole-minute MIN",
                    source_note="box-score line from ESPN via sportsdataverse-data releases")
    return dict(source_ref=f"nba_api league game logs ({names}) written by update_nba_data.py")


def unaccented(name: str) -> str:
    """Lower case without accents: nba_api writes "Jokić", most other sources "Jokic"."""
    return "".join(ch for ch in unicodedata.normalize("NFKD", name.strip().lower()) if not unicodedata.combining(ch))


def find_player(rows, name: str) -> tuple[int, str]:
    q = name.strip().lower()
    latest = max((r for r in rows if str(r["PLAYER_ID"]) == q),
                 key=lambda r: (r["GAME_DATE"], str(r["GAME_ID"])), default=None)
    if latest is not None:
        return latest["PLAYER_ID"], latest["PLAYER_NAME"]
    names = {(r["PLAYER_ID"], r["PLAYER_NAME"]) for r in rows}
    exact = [n for n in names if n[1].lower() == q]
    if len(exact) == 1:
        return exact[0]
    plain = unaccented(name)
    same = [n for n in names if unaccented(n[1]) == plain]
    if len(same) == 1:
        return same[0]
    partial = sorted({n for n in names if plain in unaccented(n[1])}, key=lambda n: n[1])
    if len(partial) == 1:
        return partial[0]
    raise LookupError(f"player {name!r} not found uniquely (matches: "
                      f"{', '.join(n[1] for n in partial[:8]) or 'none'})")


def _matchup(row):
    text = row.get("MATCHUP") or ""
    if " vs. " in text:
        return "home", text.split(" vs. ")[1].strip()
    if " @ " in text:
        return "away", text.split(" @ ")[1].strip()
    return None, None


# --------------------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------------------

def build_logs(logs: dict[str, list[dict]], selectors, *, teammates=(), date_tags=None,
               next_date=None, schedules=None, espn=False, deduplicate=False, as_of=None, source_ref="nba_api game logs",
               source_note="box-score line from nba_api LeagueGameLog"):
    schedules = schedules or {}
    date_tags = date_tags or {}
    rows = [dict(r, _season=season) for season, rs in logs.items() for r in rs]
    team_points = defaultdict(float)
    final_points = {}
    team_games = defaultdict(set)              # (season, team) -> {(date, game_id)}
    present = defaultdict(set)                 # player_id -> {(game_id, team)}
    on_team = defaultdict(set)                 # player_id -> {(season, team)}
    for r in rows:
        team, gid = r["TEAM_ABBREVIATION"], str(r["GAME_ID"])
        if r.get("TEAM_SCORE") is not None:    # ESPN rows carry the final, even if a player row is missing
            final_points[(gid, team)] = float(r["TEAM_SCORE"])
        else:
            team_points[(gid, team)] += float(r.get("PTS") or 0)
        team_games[(r["_season"], team)].add((r["GAME_DATE"][:10], gid))
        if minutes(r.get("MIN")) > 0:
            present[r["PLAYER_ID"]].add((gid, team))
        on_team[r["PLAYER_ID"]].add((r["_season"], team))
    rest = {}
    for (season, team), games in team_games.items():
        previous = None
        for day, gid in sorted(games):
            d = date.fromisoformat(day)
            rest[(gid, team)] = None if previous is None else (d - previous).days - 1
            previous = d
    mates = {}
    for name in teammates:
        try:
            mates[name] = find_player(rows, name)
        except LookupError as err:
            raise SystemExit(f"error: teammate {err}")

    next_games = _games_on(schedules, next_date, espn) if next_date else []
    out, selected = {}, set()
    for selector in selectors:
        try:
            pid, pname = find_player(rows, selector)
        except LookupError as err:
            out[selector] = dict(ids=[], games=[], gaps=[], upcoming=None, warnings=[str(err)])
            continue
        if deduplicate and pid in selected:
            continue
        selected.add(pid)
        warnings, games = [], []
        mine = sorted((r for r in rows if r["PLAYER_ID"] == pid), key=lambda r: (r["GAME_DATE"], str(r["GAME_ID"])))
        for r in mine:
            gid, team = str(r["GAME_ID"]), r["TEAM_ABBREVIATION"]
            venue, opponent = _matchup(r)
            sched = schedules.get(gid)
            if sched and sched["neutral"]:
                venue = "neutral"
            day = r["GAME_DATE"][:10]
            if sched:
                completed = sched["tip_utc"] + timedelta(hours=3)
                tip_et = _eastern(sched["tip_utc"]).strftime("%H:%M")
            else:
                completed = datetime.fromisoformat(day).replace(tzinfo=timezone.utc) + timedelta(hours=33)
                tip_et = None
            pts_for = final_points.get((gid, team), team_points[(gid, team)])
            pts_against = (final_points.get((gid, opponent), team_points.get((gid, opponent)))
                           if opponent else None)
            days = rest.get((gid, team))
            context = dict(team=team, opponent=opponent, venue=venue, result=r.get("WL") or None,
                           team_points=int(pts_for),
                           opponent_points=None if pts_against is None else int(pts_against),
                           result_margin=None if pts_against is None else int(pts_for - pts_against),
                           rest_days=days, rest=rest_bucket(days),
                           back_to_back=None if days is None else days == 0,
                           national_tv=sched["national_tv"] if sched else None, tip_et=tip_et,
                           weekday=date.fromisoformat(day).strftime("%A"))
            for name, (mid, mname) in mates.items():
                if (r["_season"], team) not in on_team[mid]:
                    context[f"with:{mname}"] = None
                else:
                    context[f"with:{mname}"] = (gid, team) in present[mid]
            for label, days_set in date_tags.items():
                context[label] = day in days_set
            stats = {k: (None if any(r.get(c) is None for c in cols) else
                         sum(r.get(c) for c in cols)) for k, cols in STATS.items()}
            stats["minutes"] = round(minutes(r.get("MIN")), 2)
            games.append(dict(game_id=gid, completed_at=completed.isoformat(), season=r["_season"],
                              role=team, stats=stats, context=context,
                              participated=stats["minutes"] > 0,
                              evidence=dict(ref=source_ref, kind="observed", as_of=as_of,
                                            note=f"{pname} ({pid}); {source_note}")))
        gaps = []
        stints = []  # [(season, team), first day, first day of the next stint or None]
        for r in mine:
            key, day = (r["_season"], r["TEAM_ABBREVIATION"]), r["GAME_DATE"][:10]
            if not stints or stints[-1][0] != key:
                if stints:
                    stints[-1][2] = day
                stints.append([key, day, None])
        played = {g["game_id"] for g in games if g["participated"]}
        for (season, team), start, end in stints:
            for day, gid in sorted(team_games[(season, team)]):
                if day >= start and (end is None or day < end) and gid not in played:
                    gaps.append(dict(game_id=gid, date=day, season=season, team=team, reason=GAP_REASON))
        upcoming = None
        if next_date:
            team = games[-1]["context"]["team"] if games else None
            match = [(gid, s) for gid, s in next_games if team in (s["home"], s["away"])]
            if not match:
                warnings.append(f"No downloaded schedule game for {team} on {next_date}; set situations by hand.")
            else:
                gid, s = match[0]
                last_day = date.fromisoformat(max(g["completed_at"] for g in games)[:10]) if games else None
                last_team_day = max((date.fromisoformat(d) for (season, t), gs in team_games.items()
                                     if t == team for d, _ in gs), default=last_day)
                days = None if last_team_day is None else (date.fromisoformat(next_date) - last_team_day).days - 1
                situations = dict(opponent=s["away"] if s["home"] == team else s["home"],
                                  venue="neutral" if s["neutral"] else "home" if s["home"] == team else "away")
                if days is not None and days >= 0:
                    situations.update(rest=rest_bucket(days), back_to_back=days == 0)
                if s["national_tv"] is not None:
                    situations["national_tv"] = s["national_tv"]
                upcoming = dict(game_id=gid, team=team, date=next_date, situations=situations)
        out[selector] = dict(ids=[pid], name=pname, games=games, gaps=gaps, upcoming=upcoming, warnings=warnings)
    return out


def _selectors(ap, players, path, slate_ids=()):
    """Keep command-line and file selectors ahead of automatically added slate IDs."""
    if path:
        try:
            lines = path.read_text(encoding="utf-8-sig").splitlines()
        except OSError as err:
            ap.error(f"--players-file: {err}")
        players = [*players, *(x.strip() for x in lines if x.strip() and not x.strip().startswith("#"))]
    players = [*players, *map(str, slate_ids)]
    if not players:
        ap.error("give --player or --players-file")
    return list(dict.fromkeys(players))


def load_roster(season_dir: Path) -> dict | None:
    """The newest roster snapshot update_nba_data.py saved (raw/<stamp>/all_players.json), as
    {source, retrieved_at, players: {id: {name, team}}}; None when there is none (ESPN-only data)."""
    for path in sorted(season_dir.glob("raw/*/all_players.json"), reverse=True):
        try:
            rows = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        try:
            fetched = json.loads((path.parent / "meta.json").read_text(encoding="utf-8")).get("fetched_at")
        except (OSError, ValueError):
            fetched = None
        return dict(source=f"nba_api CommonAllPlayers (raw/{path.parent.name}/all_players.json)",
                    retrieved_at=fetched or datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
                    players={str(r["PERSON_ID"]): dict(name=r.get("DISPLAY_FIRST_LAST"), team=r.get("TEAM_ABBREVIATION") or None)
                             for r in rows if r.get("PERSON_ID")})
    return None


def slate(logs, schedules, day: str, roster=None, *, espn=False):
    """Return the Eastern day's games, logged player IDs and compatible roster for those teams.
    Without a compatible roster, use each player's latest logged team and return no roster."""
    games = sorted((dict(game_id=gid, away=s["away"], home=s["home"], neutral=s["neutral"],
                         tip_utc=s["tip_utc"].isoformat())
                    for gid, s in _games_on(schedules, day, espn)),
                   key=lambda g: (g["tip_utc"], g["away"]))
    teams = {t for g in games for t in (g["away"], g["home"])}
    latest = {}
    for season, rows in logs.items():
        for r in rows:
            k = (r["GAME_DATE"], season)
            if r["PLAYER_ID"] not in latest or k > latest[r["PLAYER_ID"]][0]:
                latest[r["PLAYER_ID"]] = (k, r["TEAM_ABBREVIATION"])
    # Compare the full roster before narrowing to today's teams. An NBA snapshot can
    # survive an ESPN refresh, and unrelated players can share a numeric ID across feeds.
    if not roster or espn or roster["players"].keys().isdisjoint(map(str, latest)):
        ids, roster = [pid for pid, (_, team) in latest.items() if team in teams], None
    else:
        listed = {k: v for k, v in roster["players"].items() if v["team"] in teams}
        ids = [pid for pid in latest if str(pid) in listed]
        roster = dict(roster, players=listed)
    return games, sorted(ids, key=str), roster


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--player", action="append", default=[], help="Player name (unique substring accepted); repeatable")
    ap.add_argument("--players-file", type=Path, help="More players, one name a line (e.g. from prop_lab.py selectors)")
    ap.add_argument("--slate", metavar="YYYY-MM-DD|today",
                    help="Every rostered player of the teams playing that US Eastern date, with the games and roster "
                         "(the input of shared/prop_lab.py build for the daily slate page)")
    ap.add_argument("--teammate", action="append", default=[], help="Add a with:<teammate> tag; repeatable")
    ap.add_argument("--tag-dates", action="append", default=[], metavar="LABEL=YYYY-MM-DD,...",
                    help="Boolean tag for a sourced list of dates, e.g. national_tv_2025=2025-10-21,...")
    ap.add_argument("--next-date", help="Date (US Eastern) of the upcoming game, for suggested situations")
    ap.add_argument("--season", default=season_now(), help="Season folder under data/nba/ (default: current)")
    ap.add_argument("--output", type=Path, help="Write JSON here (default: print a summary only)")
    args = ap.parse_args(argv)
    season_dir = DATA_ROOT / args.season
    logs = load_logs(season_dir)
    files = sorted(season_dir.glob("game_logs_*.json"))
    source = espn_source(season_dir, files)
    schedules = load_schedules(DATA_ROOT)
    slate_block = roster = None
    ids = []
    if args.slate:
        day = _eastern(datetime.now(timezone.utc)).date().isoformat() if args.slate == "today" else args.slate
        snapshot = load_roster(season_dir)
        games, ids, roster = slate(logs, schedules, day, snapshot, espn=source is not None)
        if not games:
            raise SystemExit(f"error: no game on {day} in the downloaded schedules")
        slate_block = dict(date=day, games=games)
        if snapshot and roster is None:
            # Preserve provenance for the page warning without passing incompatible player IDs.
            slate_block["ignored_roster"] = {k: snapshot[k] for k in ("source", "retrieved_at")}
    args.player = _selectors(ap, args.player, args.players_file, ids)
    date_tags = {}
    for item in args.tag_dates:
        label, sep, days = item.partition("=")
        if not sep or not label:
            ap.error(f"--tag-dates expects LABEL=DATE,DATE, got {item!r}")
        date_tags[label] = {d.strip() for d in days.split(",") if d.strip()}
    as_of = _fetched_at(season_dir, files, source)
    players = build_logs(logs, args.player, teammates=args.teammate, date_tags=date_tags,
                         next_date=args.next_date, schedules=schedules, as_of=as_of,
                         espn=source is not None, deduplicate=bool(args.slate), **_source_labels(files, source))
    result = dict(tool_version=TOOL_VERSION, sport="NBA", generated_at=datetime.now(timezone.utc).isoformat(),
                  seasons=sorted(logs), sources=[dict(path=f.as_posix(), retrieved_at=as_of) for f in files],
                  players=players,
                  notes=["Games are prop_research GameLog records (use shared/prop_research.py); "
                         "refine `role` where a role change matters.",
                         "Gaps are team games without a log row (did not play); props on a DNP are void, "
                         "so they are not zeros.",
                         "national_tv / tip_et are untagged for games outside the downloaded schedules."])
    if slate_block:
        result.update(slate=slate_block, roster=roster)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    for selector, data in players.items():
        print(f"{selector}: {len(data['games'])} games, {len(data['gaps'])} gaps")
        for warning in data["warnings"]:
            print(f"  warning: {warning}")
        if data["upcoming"]:
            print(f"  next game situations: {data['upcoming']['situations']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
