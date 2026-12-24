"""Cloud-reachable NBA game logs: ESPN box scores from the sportsdataverse-data GitHub releases.

stats.nba.com and cdn.nba.com refuse cloud IPs, so update_nba_data.py only works on the PC.
This is the NBA counterpart of the nflverse downloads: the community dataset behind hoopR
republishes ESPN player box scores and schedules as release files on github.com, refreshed
daily (07:00 UTC in Nov-Dec), and github.com downloads work in the cloud sandbox.

It writes the files nba_game_logs.py already reads, so that tool runs unchanged:

    data/nba/<season>/game_logs_<season>.json        PlayerGameLogs-shaped rows, regular season
    data/nba/<season>/raw/espn/schedule.json         CDN leagueSchedule shape (tip, national TV, neutral)
    data/nba/<season>/espn_source.json          provenance: URLs, bytes, sha256, latest game date

    python fetch_espn_game_logs.py                   # current season plus the previous one
    python fetch_espn_game_logs.py --no-previous

Differences from the nba_api logs that the analysis must respect:
  * GAME_ID and PLAYER_ID are ESPN ids, not NBA ids; schedule and logs are both ESPN so they join.
  * MIN is whole minutes (ESPN does not publish seconds).
  * National TV is ESPN's `broadcast` field (ABC/ESPN, NBC, Prime Video, NBA TV and so on).
  * ESPN counts the NBA Cup final as a regular-season game; nba_api's Regular Season logs omit it.
    Players under 30 seconds are dropped (ESPN rounds their minutes to 0).
  * Rows with no ESPN player id cannot be kept; games where the kept rows do not add up to the
    final score are listed under `warnings` in espn_source.json. Every row carries TEAM_SCORE, the
    final, and nba_game_logs.py / settle_ledger.py use it for team points and game results.
  * The release lags the games by up to a day: check `latest_game_date` before a slate.

update_nba_data.py stays the fallback on the PC and also supplies team tables and play types,
which ESPN box scores do not.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parent
DATA_ROOT = ENGINE_ROOT / "data" / "nba"
RELEASES = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
BOX_URL = RELEASES + "/espn_nba_player_boxscores/player_box_{year}.csv"
SCHEDULE_URL = RELEASES + "/espn_nba_schedules/nba_schedule_{year}.csv"
SOURCE_FILE = "espn_source.json"
SOURCE_NAME = "ESPN player box scores via sportsdataverse-data releases"
REGULAR_SEASON = "2"  # ESPN season_type: 2 regular, 3 playoffs, 5 play-in
RETRIES, TIMEOUT_S = 3, 120

# ESPN tricodes that differ from the NBA's; every other team already matches.
NBA_TRICODE = {"NY": "NYK", "SA": "SAS", "GS": "GSW", "NO": "NOP", "UTAH": "UTA", "WSH": "WAS"}

NBA_TEAMS = frozenset(
    "ATL BKN BOS CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR "
    "SAC SAS TOR UTA WAS".split())  # ESPN also files the All-Star teams (WORLD, STARS) under season_type 2

Record = dict


def tricode(espn: str) -> str:
    return NBA_TRICODE.get(espn, espn)


def season_label(start_year: int) -> str:
    return f"{start_year}-{(start_year + 1) % 100:02d}"


def espn_year(season: str) -> int:
    """ESPN names a season by the year it ends: 2026-27 is 2027."""
    return int(season[:4]) + 1


def previous_season(season: str) -> str:
    return season_label(int(season[:4]) - 1)


def download(url: str) -> bytes:
    last: Exception | None = None
    for attempt in range(RETRIES + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "k7-nba-logs"}),
                                        timeout=TIMEOUT_S) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            if err.code < 500:
                raise SystemExit(f"error: {url}: HTTP {err.code}") from err
            last = err
        except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
            last = err
        time.sleep(2 ** attempt)
    raise SystemExit(f"error: {url}: failed after {RETRIES + 1} attempts ({last!r})")


def _read(raw: bytes) -> list[Record]:
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


def _num(value: str | None) -> float | None:
    if value is None:
        return None
    s = value.strip()
    if not s or s.upper() in ("NA", "NAN", "NULL", "NONE"):
        return None
    n = float(s)
    return n if math.isfinite(n) else None


def _int(value: str | None) -> int | None:
    n = _num(value)
    return None if n is None else int(n)


def _flag(value: str | None) -> bool:
    return str(value).strip().lower() == "true"


# --------------------------------------------------------------------------------------
# Box scores -> nba_api PlayerGameLogs rows
# --------------------------------------------------------------------------------------

def build_rows(raw: bytes, season: str) -> tuple[list[Record], list[str]]:
    """Regular-season rows for players who played, in the shape nba_game_logs.py reads."""
    rows, warnings = [], []
    kept_points: dict[tuple[str, str], float] = {}
    final_score: dict[tuple[str, str], int] = {}
    skipped_no_id = 0
    for r in _read(raw):
        if r["season_type"] != REGULAR_SEASON:
            continue
        team, opp = tricode(r["team_abbreviation"]), tricode(r["opponent_team_abbreviation"])
        if team not in NBA_TEAMS or opp not in NBA_TEAMS:
            continue
        key = (r["game_id"], r["team_id"])
        score = _int(r["team_score"])
        if score is not None:
            final_score[key] = score
        if _flag(r["did_not_play"]) or (_num(r["minutes"]) or 0) <= 0:
            continue
        player_id, team_id = _int(r["athlete_id"]), _int(r["team_id"])
        if player_id is None:
            skipped_no_id += 1
            continue
        if team_id is None:
            continue
        home = r["home_away"] == "home"
        pts, reb, ast = _int(r["points"]), _int(r["rebounds"]), _int(r["assists"])
        stl, blk = _int(r["steals"]), _int(r["blocks"])
        tens = sum(1 for v in (pts, reb, ast, stl, blk) if (v or 0) >= 10)
        kept_points[key] = kept_points.get(key, 0) + (pts or 0)
        rows.append({
            "SEASON_YEAR": season, "PLAYER_ID": player_id,
            "PLAYER_NAME": r["athlete_display_name"], "TEAM_ID": team_id,
            "TEAM_ABBREVIATION": team, "GAME_ID": r["game_id"],
            "GAME_DATE": f"{r['game_date'][:10]}T00:00:00",
            "MATCHUP": f"{team} vs. {opp}" if home else f"{team} @ {opp}",
            "WL": "W" if _flag(r["team_winner"]) else "L", "MIN": _num(r["minutes"]),
            "FGM": _int(r["field_goals_made"]), "FGA": _int(r["field_goals_attempted"]),
            "FG3M": _int(r["three_point_field_goals_made"]), "FG3A": _int(r["three_point_field_goals_attempted"]),
            "FTM": _int(r["free_throws_made"]), "FTA": _int(r["free_throws_attempted"]),
            "OREB": _int(r["offensive_rebounds"]), "DREB": _int(r["defensive_rebounds"]), "REB": reb,
            "AST": ast, "TOV": _int(r["turnovers"]), "STL": stl, "BLK": blk, "PF": _int(r["fouls"]),
            "PTS": pts, "PLUS_MINUS": _int(r["plus_minus"]), "TEAM_SCORE": score,
            "DD2": int(tens >= 2), "TD3": int(tens >= 3),
        })
    if skipped_no_id:
        warnings.append(f"{season}: {skipped_no_id} box-score rows have no ESPN player id and were dropped")
    short = sorted(k for k, pts in kept_points.items() if k in final_score and pts != final_score[k])
    for gid, team_id in short:
        warnings.append(f"{season}: game {gid} team {team_id}: kept player points {int(kept_points[(gid, team_id)])} "
                        f"!= final score {final_score[(gid, team_id)]} (a player row is missing; TEAM_SCORE is the final)")
    rows.sort(key=lambda x: (x["GAME_DATE"], x["GAME_ID"], x["TEAM_ID"], x["PLAYER_ID"]))
    return rows, warnings


def brief_appearances(raw: bytes) -> list[Record]:
    """Players who appeared for under 30 seconds. build_rows drops them because ESPN rounds their
    minutes to 0, but they did play, which matters to a check on who played."""
    return [{"GAME_ID": r["game_id"], "PLAYER_NAME": r["athlete_display_name"]} for r in _read(raw)
            if r["season_type"] == REGULAR_SEASON and not _flag(r["did_not_play"])
            and (_num(r["minutes"]) or 0) <= 0]


# --------------------------------------------------------------------------------------
# Schedule -> CDN leagueSchedule shape (what nba_game_logs.load_schedules reads)
# --------------------------------------------------------------------------------------

def build_schedule(raw: bytes) -> dict:
    by_day: dict[str, list[Record]] = {}
    for r in _read(raw):
        home, away = tricode(r["home_abbreviation"]), tricode(r["away_abbreviation"])
        start = (r.get("start_date") or "").strip()
        if not start or start.upper() == "NA" or home not in NBA_TEAMS or away not in NBA_TEAMS:
            continue
        try:
            datetime.fromisoformat(start.replace("Z", "+00:00"))
        except ValueError:
            continue
        broadcast = (r.get("broadcast") or "").strip()
        national = [broadcast] if broadcast and broadcast.upper() != "NA" else []
        by_day.setdefault(r["game_date"][:10], []).append({
            "gameId": r["game_id"], "gameDateTimeUTC": start,
            "isNeutral": _flag(r["neutral_site"]),
            "broadcasters": {"nationalBroadcasters": national},
            "homeTeam": {"teamTricode": home}, "awayTeam": {"teamTricode": away},
        })
    return {"leagueSchedule": {"source": SOURCE_NAME, "gameDates": [
        {"gameDate": day, "games": sorted(games, key=lambda g: g["gameDateTimeUTC"])}
        for day, games in sorted(by_day.items())]}}


# --------------------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------------------

def _write(path: Path, text: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fetch_logs(season: str, fetcher=download) -> tuple[list[Record], list[str], Record]:
    """One season's rows in memory only (nothing written), with the source's URL, bytes and sha256."""
    url = BOX_URL.format(year=espn_year(season))
    box = fetcher(url)
    rows, warnings = build_rows(box, season)
    return rows, warnings, {"url": url, "bytes": len(box), "sha256": hashlib.sha256(box).hexdigest(),
                            "brief_appearances": brief_appearances(box)}


def fetch_season(season: str, root: Path, log_dir: Path, fetcher=download) -> tuple[Record, list[str]]:
    """Download one season's box scores and schedule. Logs go in log_dir (the current season's folder,
    like update_nba_data.py); the schedule goes in that season's own folder."""
    year = espn_year(season)
    box_url, schedule_url = BOX_URL.format(year=year), SCHEDULE_URL.format(year=year)
    box, schedule = fetcher(box_url), fetcher(schedule_url)
    rows, warnings = build_rows(box, season)
    if not rows:
        raise SystemExit(f"error: no regular-season rows in {box_url}")
    log_name = f"game_logs_{season}.json"
    log_sha = _write(log_dir / log_name, json.dumps(rows))
    _write(root / season / "raw" / "espn" / "schedule.json", json.dumps(build_schedule(schedule)))
    info = {
        "season": season, "log_file": log_name, "log_sha256": log_sha, "rows": len(rows),
        "games": len({r["GAME_ID"] for r in rows}), "latest_game_date": rows[-1]["GAME_DATE"][:10],
        "box_url": box_url, "box_bytes": len(box), "box_sha256": hashlib.sha256(box).hexdigest(),
        "schedule_url": schedule_url, "schedule_bytes": len(schedule),
        "schedule_sha256": hashlib.sha256(schedule).hexdigest(),
        "brief_appearances": brief_appearances(box),
    }
    return info, warnings


def main(argv: list[str] | None = None, fetcher=download, data_root: Path | None = None) -> int:
    sys.path.insert(0, str(ENGINE_ROOT))
    from nba_game_logs import season_now
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--season", default=season_now(), help="Season folder under data/nba/ (default: current)")
    ap.add_argument("--no-previous", action="store_true",
                    help="Skip the previous season (early-season projections use it)")
    args = ap.parse_args(argv)
    root = data_root or DATA_ROOT
    season_dir = root / args.season
    seasons = [args.season] + ([] if args.no_previous else [previous_season(args.season)])
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    infos, warnings = [], []
    for season in seasons:
        info, warn = fetch_season(season, root, season_dir, fetcher)
        infos.append(info)
        warnings += warn
    _write(season_dir / SOURCE_FILE, json.dumps({
        "source": SOURCE_NAME, "fetched_at": fetched_at, "seasons": infos, "warnings": warnings,
        "caveats": ["ESPN ids, not NBA ids", "MIN is whole minutes", "national_tv is ESPN's broadcast field"],
    }, indent=1) + "\n")
    for info in infos:
        print(f"{info['season']}: {info['rows']} rows, {info['games']} games, "
              f"latest game {info['latest_game_date']}")
    for w in warnings:
        print(f"warning: {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
