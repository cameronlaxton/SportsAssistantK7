"""Per-player NFL game logs with situational tags, built from free nflverse captures.

Reads nflverse play-by-play files (.csv or .csv.gz) and the nflverse schedule (games.csv)
and writes prop_research-ready game records: per-game stats plus context tags for the
situational splits (opponent, venue, prime time, slot, division, spread, QB, rest, weather).

    python nfl_game_logs.py \\
        --pbp team_profiles/2026/sources/nflverse-pbp-2025-<date>.csv.gz \\
              team_profiles/2026/sources/nflverse-pbp-2026-<date>.csv.gz \\
        --games team_profiles/2026/sources/nflverse-games-<date>.csv \\
        --player G.Kittle --player "J.Daniels@WAS" --next 2026_15_WAS_SF \\
        --output review_artifacts/<slate>/game_logs.json
    python ../shared/prop_research.py --logs review_artifacts/<slate>/game_logs.json \\
        --player Kittle --stat receiving_yards --line 52.5 --suggested --volume-stat targets

The NFL counterpart of nba_reasoning_engine/nba_game_logs.py: both write the same JSON for
the shared, sport-agnostic shared/prop_research.py.

A player selector is a play-by-play name ("G.Kittle"), a name restricted to a team
("G.Kittle@SF") or a gsis id ("00-0033288"). --next names an upcoming game in games.csv;
its tags are written as each player's suggested prop_research `situations`. --players-file
adds one selector a line (e.g. gsis ids from `shared/prop_lab.py selectors --sport NFL`).

Play-by-play only shows players who recorded a target, carry, pass or sack. A team game
with no event for the player is listed under `gaps` (with its season), never silently added as a zero:
confirm it with snap counts or a box score (active with zero → add a zero game; inactive
→ leave it out). Totals come from play-by-play sums and can differ slightly from official
box scores (laterals, some penalty yardage); the evidence note says so.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

TOOL_VERSION = "1.0.0"
PRIME_TIME_FROM = 19  # kickoff hour, US Eastern; TNF/SNF/MNF and Saturday night games
GAP_REASON = ("no play-by-play event: inactive, or active with no target/carry/attempt. "
              "Confirm with snap counts or a box score before adding a zero game.")


# --------------------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------------------

def _open(path: Path):
    return gzip.open(path, "rt", encoding="utf-8", newline="") if path.suffix == ".gz" else \
        open(path, encoding="utf-8", newline="")


def _float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _flag(value) -> bool:
    return str(value).strip() in ("1", "1.0", "TRUE", "True", "true")


def _whole(value):
    return int(value) if isinstance(value, float) and value.is_integer() else value


def _nth_sunday(year: int, month: int, n: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))


def eastern_offset(day: date) -> timedelta:
    """US Eastern UTC offset: DST from the second Sunday of March to the first of November."""
    dst = _nth_sunday(day.year, 3, 2) <= day < _nth_sunday(day.year, 11, 1)
    return timedelta(hours=-4 if dst else -5)


def kickoff_utc(gameday: str, gametime: str | None) -> datetime:
    day = date.fromisoformat(gameday)
    hour, minute = (int(x) for x in gametime.split(":")[:2]) if gametime else (23, 59)
    local = datetime(day.year, day.month, day.day, hour, minute)
    return (local - eastern_offset(day)).replace(tzinfo=timezone.utc)


def spread_band(team_spread):
    if team_spread is None:
        return None
    s = team_spread
    if s == 0:
        return "pick'em"
    side = "favored by" if s < 0 else "underdog by"
    size = abs(s)
    return f"{side} {'7+' if size >= 7 else '3-6.5' if size >= 3 else 'under 3'}"


def slot(weekday: str, gametime: str | None):
    if not gametime:
        return None
    hour = int(gametime.split(":")[0])
    if hour >= PRIME_TIME_FROM:
        return f"{weekday} night"
    if weekday == "Sunday":
        return "Sunday early" if hour < 16 else "Sunday late"
    return f"{weekday} day"


def _source_record(path: Path):
    meta = path.with_name(path.name + ".metadata.json")
    retrieved = None
    if meta.exists():
        try:
            retrieved = json.loads(meta.read_text(encoding="utf-8")).get("retrieved_at")
        except (OSError, ValueError):
            retrieved = None
    if not retrieved:
        retrieved = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return dict(path=path.as_posix(), sha256=digest, retrieved_at=retrieved,
                retrieved_from_metadata=meta.exists())


# --------------------------------------------------------------------------------------
# Schedule tags
# --------------------------------------------------------------------------------------

def set_rest_from_dates(games) -> None:
    """Overwrite away_rest/home_rest with days since the team's previous game that season.

    The schedule file keeps its original rest values when a game is moved (2026 Week 16 Saturday
    games). A team's first listed game of a season has no earlier date, so the file's value stays.
    """
    previous = {}
    for game in sorted((g for g in games if g.get("gameday")), key=lambda g: g["gameday"]):
        day = date.fromisoformat(game["gameday"])
        for side in ("away", "home"):
            key = (game.get("season"), game[f"{side}_team"])
            if key in previous:
                game[f"{side}_rest"] = str((day - previous[key]).days)
            previous[key] = day


def load_schedule(path: Path) -> dict:
    with _open(path) as fh:
        schedule = {row["game_id"]: row for row in csv.DictReader(fh)}
    set_rest_from_dates(schedule.values())
    return schedule


def game_context(game: dict, team: str) -> dict:
    """Situational tags for `team` in one schedule row. Missing source values stay None."""
    home = game["home_team"] == team
    if not home and game["away_team"] != team:
        raise ValueError(f"{team} did not play in {game['game_id']}")
    opponent = game["away_team"] if home else game["home_team"]
    gametime = (game.get("gametime") or "").strip() or None
    spread_line = _float(game.get("spread_line"))
    team_spread = None if spread_line is None else (-spread_line if home else spread_line)
    total_line = _float(game.get("total_line"))
    pts_for = _float(game.get("home_score" if home else "away_score"))
    pts_against = _float(game.get("away_score" if home else "home_score"))
    side, other = ("home", "away") if home else ("away", "home")
    neutral = (game.get("location") or "").strip().lower() == "neutral"
    tags = dict(
        team=team,
        opponent=opponent,
        venue="neutral" if neutral else side,
        designated_home=home,
        season_type=game.get("game_type") or None,
        week=_whole(_float(game.get("week"))),
        weekday=game.get("weekday") or None,
        kickoff_et=gametime,
        prime_time=None if gametime is None else int(gametime.split(":")[0]) >= PRIME_TIME_FROM,
        slot=slot(game.get("weekday") or "", gametime),
        division=None if game.get("div_game") in (None, "") else _flag(game["div_game"]),
        team_spread=team_spread,
        spread_role=None if team_spread is None else
        "favorite" if team_spread < 0 else "underdog" if team_spread > 0 else "pick",
        spread_band=spread_band(team_spread),
        total_line=total_line,
        implied_team_total=None if total_line is None or team_spread is None
        else round(total_line / 2 - team_spread / 2, 2),
        team_points=_whole(pts_for),
        opponent_points=_whole(pts_against),
        result_margin=None if pts_for is None or pts_against is None else _whole(pts_for - pts_against),
        rest_days=_whole(_float(game.get(f"{side}_rest"))),
        opponent_rest_days=_whole(_float(game.get(f"{other}_rest"))),
        qb=game.get(f"{side}_qb_name") or None,
        opponent_qb=game.get(f"{other}_qb_name") or None,
        coach=game.get(f"{side}_coach") or None,
        opponent_coach=game.get(f"{other}_coach") or None,
        roof=game.get("roof") or None,
        surface=game.get("surface") or None,
        temp=_whole(_float(game.get("temp"))),
        wind=_whole(_float(game.get("wind"))),
    )
    return tags


def upcoming_situations(game: dict, team: str) -> dict:
    """Suggested prop_research situations for the next game (tags known before kickoff)."""
    tags = game_context(game, team)
    keys = ("opponent", "venue", "prime_time", "division", "spread_role", "spread_band", "slot", "roof")
    return {k: tags[k] for k in keys if tags[k] is not None}


# --------------------------------------------------------------------------------------
# Play-by-play aggregation
# --------------------------------------------------------------------------------------

def _add(store, key, game_id, stat, amount=1.0):
    store[key][game_id][stat] += amount


def aggregate(pbp_paths, *, postseason=False):
    """Return ({(player_id, name, team): {game_id: stats}}, {(game_id, team): team stats})."""
    players = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    teams = defaultdict(lambda: defaultdict(float))
    longest = defaultdict(float)
    seasons = set()
    for path in pbp_paths:
        with _open(path) as fh:
            for r in csv.DictReader(fh):
                if r.get("season_type") not in (("REG", "POST") if postseason else ("REG",)):
                    continue
                if r.get("play_type") not in ("pass", "run", "qb_spike") or _flag(r.get("two_point_attempt")) \
                        or _flag(r.get("play_deleted")):
                    continue
                gid, team = r["game_id"], r["posteam"]
                seasons.add(int(r["season"]))
                sack, scramble = _flag(r.get("sack")), _flag(r.get("qb_scramble"))
                pass_attempt = _flag(r.get("pass_attempt"))
                is_pass = r["play_type"] in ("pass", "qb_spike")  # books count spikes as attempts
                if (pass_attempt or sack or scramble) and r["play_type"] != "qb_spike":
                    teams[(gid, team)]["team_dropbacks"] += 1
                if is_pass and pass_attempt and not sack:
                    teams[(gid, team)]["team_pass_attempts"] += 1
                complete = _flag(r.get("complete_pass"))
                pass_td = _flag(r.get("pass_touchdown"))
                if r["play_type"] == "pass" and r.get("receiver_player_id") and not sack:
                    key = (r["receiver_player_id"], r["receiver_player_name"], team)
                    _add(players, key, gid, "targets")
                    _add(players, key, gid, "air_yards", _float(r.get("air_yards")) or 0.0)
                    if complete:
                        yards = _float(r.get("receiving_yards")) or 0.0
                        _add(players, key, gid, "receptions")
                        _add(players, key, gid, "receiving_yards", yards)
                        longest[(key, gid, "longest_reception")] = max(
                            longest[(key, gid, "longest_reception")], yards)
                        if pass_td:
                            _add(players, key, gid, "receiving_tds")
                if is_pass and r.get("passer_player_id"):
                    key = (r["passer_player_id"], r["passer_player_name"], team)
                    if sack:
                        _add(players, key, gid, "sacks_taken")
                    elif pass_attempt:
                        _add(players, key, gid, "passing_attempts")
                        if complete:
                            _add(players, key, gid, "passing_completions")
                            _add(players, key, gid, "passing_yards", _float(r.get("passing_yards")) or 0.0)
                        if pass_td:
                            _add(players, key, gid, "passing_tds")
                        if _flag(r.get("interception")):
                            _add(players, key, gid, "interceptions")
                if r["play_type"] == "run" and r.get("rusher_player_id") and not _flag(r.get("qb_kneel")):
                    key = (r["rusher_player_id"], r["rusher_player_name"], team)
                    yards = _float(r.get("rushing_yards")) or 0.0
                    _add(players, key, gid, "rushing_attempts")
                    _add(players, key, gid, "rushing_yards", yards)
                    longest[(key, gid, "longest_rush")] = max(longest[(key, gid, "longest_rush")], yards)
                    if _flag(r.get("rush_touchdown")):
                        _add(players, key, gid, "rushing_tds")
                    if scramble:
                        _add(players, key, gid, "scrambles")
    for (key, gid, stat), value in longest.items():
        if gid in players[key]:
            players[key][gid][stat] = value
    return players, teams, seasons


def _final_stats(raw: dict, team_stats: dict) -> dict:
    stats = {k: _whole(v) for k, v in raw.items()}
    for k in ("targets", "receptions", "receiving_yards", "receiving_tds", "rushing_attempts",
              "rushing_yards", "rushing_tds"):
        stats.setdefault(k, 0)
    if stats.get("passing_attempts") or stats.get("sacks_taken"):
        for k in ("passing_attempts", "passing_completions", "passing_yards", "passing_tds",
                  "interceptions", "sacks_taken"):
            stats.setdefault(k, 0)
        stats["passing_rushing_yards"] = _whole(float(stats["passing_yards"]) + stats["rushing_yards"])
    stats["rushing_receiving_yards"] = _whole(float(stats["rushing_yards"]) + stats["receiving_yards"])
    stats["anytime_tds"] = stats["rushing_tds"] + stats["receiving_tds"]
    for k, v in team_stats.items():
        stats[k] = _whole(v)
    return stats


# --------------------------------------------------------------------------------------
# Player selection and output
# --------------------------------------------------------------------------------------

def _select(players: dict, selector: str):
    name, _, team = selector.partition("@")
    by_id = defaultdict(set)
    for (pid, pname, pteam) in players:
        if pid == name or pname == name:
            by_id[pid].add(pteam)
    if team:
        by_id = {pid: teams for pid, teams in by_id.items() if team in teams}
    return {pid: sorted(teams) for pid, teams in by_id.items()}


def slate(players: dict, schedule: dict, day: str):
    """The games on one gameday and every player whose latest play-by-play game was for one of
    their teams (no roster capture exists for NFL). Returns (games, gsis ids)."""
    games = sorted((dict(game_id=gid, away=g["away_team"], home=g["home_team"],
                         neutral=str(g.get("location") or "").lower() == "neutral",
                         tip_utc=kickoff_utc(g["gameday"], g.get("gametime")).isoformat())
                    for gid, g in schedule.items() if g["gameday"] == day),
                   key=lambda g: (g["tip_utc"], g["away"]))
    teams = {t for g in games for t in (g["away"], g["home"])}
    latest = {}
    for (pid, _, team), per_game in players.items():
        for gid in per_game:
            game = schedule.get(gid)
            if game and (pid not in latest or game["gameday"] > latest[pid][0]):
                latest[pid] = (game["gameday"], team)
    return games, sorted(pid for pid, (_, team) in latest.items() if team in teams)


def build_logs(pbp_paths, games_path, selectors, *, next_game=None, postseason=False, slate_day=None):
    pbp_paths = [Path(p) for p in pbp_paths]
    games_path = Path(games_path)
    schedule = load_schedule(games_path)
    players, teams, seasons = aggregate(pbp_paths, postseason=postseason)
    slate_block = None
    if slate_day:
        games, ids = slate(players, schedule, slate_day)
        slate_block = dict(date=slate_day, games=games)
        selectors = list(dict.fromkeys([*selectors, *ids]))
    sources = [_source_record(p) for p in [*pbp_paths, games_path]]
    as_of = max(datetime.fromisoformat(s["retrieved_at"]) for s in sources).isoformat()
    ref = (f"nflverse play-by-play ({', '.join(p.name for p in pbp_paths)}) and schedule "
           f"({games_path.name})")
    note = ("Per-game sums from play-by-play (two-point tries, kneels and deleted plays excluded); "
            "can differ slightly from official box scores. Context tags from games.csv.")
    out, selected = {}, set()
    for selector in selectors:
        matches = _select(players, selector)
        warnings = []
        if not matches:
            out[selector] = dict(ids=[], games=[], gaps=[], upcoming=None,
                                 warnings=["No play-by-play events match this selector."])
            continue
        if len(matches) > 1:
            out[selector] = dict(ids=sorted(matches), games=[], gaps=[], upcoming=None,
                                 warnings=[f"Selector matches several players {matches}; use NAME@TEAM or a gsis id."])
            continue
        pid = next(iter(matches))
        if slate_day and pid in selected:
            continue  # explicit selectors come before the slate's automatic GSIS IDs
        selected.add(pid)
        display_name, named_at = None, None
        rows, by_team_season = [], defaultdict(set)
        for (kid, kname, kteam), per_game in players.items():
            if kid != pid:
                continue
            for gid, raw in per_game.items():
                game = schedule.get(gid)
                if game is None:
                    warnings.append(f"{gid} is not in {games_path.name}; skipped.")
                    continue
                tags = game_context(game, kteam)
                completed = kickoff_utc(game["gameday"], tags["kickoff_et"]) + timedelta(hours=4)
                if kname and (named_at is None or completed > named_at):
                    display_name, named_at = kname, completed
                season = int(game["season"])
                by_team_season[(kteam, season)].add(gid)
                role = f"{kteam} with QB {tags['qb']}" if tags["qb"] else kteam
                rows.append(dict(game_id=gid, completed_at=completed.isoformat(), season=season,
                                 role=role, stats=_final_stats(raw, teams.get((gid, kteam), {})),
                                 context=tags,
                                 evidence=dict(ref=ref, kind="derived", as_of=as_of,
                                               note=f"{kname} ({pid}). {note}")))
        rows.sort(key=lambda r: r["completed_at"])
        gaps = []
        for (team, season), played in sorted(by_team_season.items()):
            first = min(schedule[g]["gameday"] for g in played)
            for gid, game in schedule.items():
                if (int(game["season"]) != season or team not in (game["home_team"], game["away_team"])
                        or game.get("game_type") not in (("REG", "WC", "DIV", "CON", "SB") if postseason else ("REG",))
                        or _float(game.get("home_score")) is None or game["gameday"] < first or gid in played):
                    continue
                gaps.append(dict(game_id=gid, date=game["gameday"], season=season, team=team,
                                 opponent=game_context(game, team)["opponent"], reason=GAP_REASON))
        upcoming = None
        if next_game:
            game = schedule.get(next_game)
            current_team = rows[-1]["context"]["team"] if rows else None
            if game is None:
                warnings.append(f"--next {next_game} is not in {games_path.name}.")
            elif current_team not in (game["home_team"], game["away_team"]):
                warnings.append(f"Latest team {current_team} is not in {next_game}; no situations suggested.")
            else:
                upcoming = dict(game_id=next_game, team=current_team,
                                situations=upcoming_situations(game, current_team))
        out[selector] = dict(ids=[pid], name=display_name or selector, games=rows,
                             gaps=sorted(gaps, key=lambda g: g["date"]), upcoming=upcoming, warnings=warnings)
    return dict(tool_version=TOOL_VERSION, generated_at=datetime.now(timezone.utc).isoformat(),
                seasons=sorted(seasons), postseason=postseason, sources=sources, players=out,
                **({"slate": slate_block} if slate_block else {}),
                notes=["Games are prop_research GameLog records; set each report's current_role "
                       "and refine roles where a role change matters.",
                       "Gaps are team games with no play-by-play event for the player; never treat them "
                       "as zeros without checking snap counts or a box score."])


def _selectors(ap, players, path):
    """--player values, then the --players-file lines (blank lines and # comments skipped), once each."""
    if path:
        try:
            lines = path.read_text(encoding="utf-8-sig").splitlines()
        except OSError as err:
            ap.error(f"--players-file: {err}")
        players = [*players, *(x.strip() for x in lines if x.strip() and not x.strip().startswith("#"))]
    if not players:
        ap.error("give --player or --players-file")
    return list(dict.fromkeys(players))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pbp", nargs="+", required=True, type=Path, help="nflverse play-by-play .csv or .csv.gz files")
    ap.add_argument("--games", required=True, type=Path, help="nflverse games.csv (schedule, lines, QBs)")
    ap.add_argument("--player", action="append", default=[],
                    help="Play-by-play name, NAME@TEAM, or gsis id; repeat for several players")
    ap.add_argument("--players-file", type=Path, help="More players, one selector a line (e.g. from prop_lab.py selectors)")
    ap.add_argument("--slate", metavar="YYYY-MM-DD",
                    help="Every player of the teams playing that gameday, with the games (input of prop_lab.py build)")
    ap.add_argument("--next", dest="next_game", help="Upcoming game_id in games.csv for suggested situations")
    ap.add_argument("--postseason", action="store_true", help="Include playoff games")
    ap.add_argument("--output", type=Path, help="Write JSON here (default: print a summary only)")
    args = ap.parse_args(argv)
    if not args.slate or args.players_file:   # a slate run may name no players
        args.player = _selectors(ap, args.player, args.players_file)
    result = build_logs(args.pbp, args.games, args.player, next_game=args.next_game,
                        postseason=args.postseason, slate_day=args.slate)
    if args.slate and not result.get("slate", {}).get("games"):
        ap.error(f"no game on {args.slate} in {args.games.name}")
    if args.output:
        if args.output.resolve() in {p.resolve() for p in [*args.pbp, args.games]}:
            ap.error("output must not overwrite an input file")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    for selector, data in result["players"].items():
        print(f"{selector}: {len(data['games'])} games, {len(data['gaps'])} gaps, ids {data['ids']}")
        for warning in data["warnings"]:
            print(f"  warning: {warning}")
        if data["upcoming"]:
            print(f"  next game situations: {data['upcoming']['situations']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
