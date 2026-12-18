"""settle_ledger.py: grade every open ledger entry from the repository's own data (scheduled run).

Run after the data refresh. It needs no hand-made logs:

    python shared/settle_ledger.py                       # NBA and NFL, slates through yesterday (US Eastern)
    python shared/settle_ledger.py --sport nba --through 2026-12-16 --dry-run

* NBA: reads the league game logs `nba_reasoning_engine/update_nba_data.py` wrote (raw data lives
  only where that updater runs, i.e. Cam's PC); if they are missing or end before the newest open
  slate, uses ESPN box scores from `fetch_espn_game_logs.py` (in memory) when they go further. Each
  settlement's `source` names which one ("nba_api league game logs ..." or "ESPN player box
  scores ..."). Builds player logs with `nba_game_logs.py` for
  every open prop, and takes final scores for game bets from the same logs.
* NFL: reads the newest nflverse captures under `nfl_prediction_engine/team_profiles/*/sources/`
  (`update_nfl_data.py`), builds player logs with `nfl_game_logs.py` (props should carry
  `selection.log_key`, the play-by-play name such as `G.Kittle`), and takes final scores from
  games.csv.
* Everything is then passed to `bet_ledger.py settle`, so its rules apply: DNP voids (NBA),
  NFL gaps stay open for a box score, existing settlements are never changed without --regrade,
  parlays are re-derived from their legs.

Entries it cannot grade stay open and are listed, never guessed. Exit code 0 even with open
entries; 2 on a ledger error.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import bet_ledger as bl
import subprocess
from contextlib import nullcontext
from ledger_io import transaction, SyncError

REPO = Path(__file__).resolve().parent.parent
NBA_ENGINE = REPO / "nba_reasoning_engine"
NFL_ENGINE = REPO / "nfl_prediction_engine"


def yesterday_eastern(now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    return (now.astimezone(ZoneInfo("America/New_York")).date() - timedelta(days=1)).isoformat()


def open_singles(state: dict, sport: str, through: str) -> list[dict]:
    return [e for e in state.values() if e["kind"] == "single" and e["sport"] == sport
            and not e.get("settlement") and not e.get("voided") and e["slate_date"] <= through]


# ------------------------------------------------------------------ NBA

def _latest_day(logs: dict) -> str:
    return max((r["GAME_DATE"][:10] for rows in logs.values() for r in rows), default="")


def nba_inputs(entries: list[dict], fetcher=None):
    """Return (logs dict, {game_key: (away, home)}, source text, notes).

    Uses the repo's nba_api logs. When a needed season is missing, or ends before the newest open
    slate in that season and the ESPN box scores (fetch_espn_game_logs.py, downloaded in memory,
    nothing overwritten) go further, those are used instead, and the source text says so."""
    sys.path.insert(0, str(NBA_ENGINE))
    import nba_game_logs as ngl  # noqa: E402
    import fetch_espn_game_logs as espn  # noqa: E402
    need_by_season: dict[str, str] = {}
    for e in entries:
        s = ngl.season_now(datetime.fromisoformat(e["slate_date"]).date())
        need_by_season[s] = max(need_by_season.get(s, ""), e["slate_date"])
    seasons = sorted(need_by_season)
    logs, disk_sources = {}, {}
    for season in seasons:
        season_dir = ngl.DATA_ROOT / season
        try:
            loaded = ngl.load_logs(season_dir)
        except SystemExit:          # the loader exits when the season was never downloaded
            continue
        logs.update(loaded)
        files = sorted(season_dir.glob("game_logs_*.json"))
        label = ngl.source_labels(season_dir, files)["source_ref"]
        is_espn = ngl.espn_source(season_dir, files) is not None
        for loaded_season in loaded:
            disk_sources[loaded_season] = (label, is_espn)
    notes, espn_boxes = [], {}
    for season in seasons:
        need = need_by_season[season]
        have = _latest_day({season: logs[season]}) if logs.get(season) else ""
        if have >= need:
            continue
        try:
            rows, warnings, box = espn.fetch_logs(season, fetcher or espn.download)
            notes += warnings
            latest = _latest_day({season: rows})
            if latest > have:
                _, disk_is_espn = disk_sources.get(season, (None, False))
                what = "local ESPN logs" if disk_is_espn else "nba_api logs"
                notes.append(f"{what} {'missing' if not have else 'end ' + have}; slate needs {need}: "
                             f"graded from ESPN box scores (latest game {latest})")
                logs[season] = rows
                espn_boxes[season] = f"{box['url'].rsplit('/', 1)[-1]} sha256 {box['sha256'][:12]}"
        except (SystemExit, OSError) as err:   # download() exits on an HTTP error
            notes.append(f"ESPN fallback unavailable: {err}")
    if not logs:
        return None, {}, None, notes + [f"no NBA game logs for {seasons} under {ngl.DATA_ROOT}; "
                                        "run update_nba_data.py (PC) or fetch_espn_game_logs.py first"]
    players = sorted({e["selection"]["player"] for e in entries if e["market"] == "player_prop"})
    built = ngl.build_logs(logs, players) if players else {}
    games = {}
    for rows in logs.values():
        for r in rows:
            games.setdefault(str(r["GAME_ID"]), []).append(r)
    scores = {}
    for gid, rows in games.items():
        final_pts, sum_pts, home, away = {}, {}, None, None
        for r in rows:
            team = r["TEAM_ABBREVIATION"]
            team_score = r.get("TEAM_SCORE")
            if team_score is not None:
                if not bl._finite(team_score):
                    break
                final_pts[team] = team_score
            else:
                if not bl._finite(r.get("PTS")):
                    break
                sum_pts[team] = sum_pts.get(team, 0) + r["PTS"]
            if " vs. " in r.get("MATCHUP", ""):
                home = team
            elif " @ " in r.get("MATCHUP", ""):
                away = team
        else:
            if home and away:
                day = rows[0]["GAME_DATE"][:10]
                pts = {t: final_pts[t] if t in final_pts else sum_pts[t] for t in (away, home)}
                scores[f"{day}:{away}@{home}"] = (pts[away], pts[home])
    notes += [w for p in built.values() for w in p.get("warnings", [])]
    # files on disk are labelled by who wrote them (update_nba_data.py or fetch_espn_game_logs.py)
    disk_parts = list(dict.fromkeys(
        disk_sources[s][0] for s in seasons if s not in espn_boxes and s in disk_sources))
    parts = disk_parts + (
        [f"ESPN player box scores via sportsdataverse-data releases ({', '.join(espn_boxes.values())})"]
        if espn_boxes else [])
    source = "; ".join(parts)
    return dict(generated_at=datetime.now(timezone.utc).isoformat(), players=built), scores, source, notes


# ------------------------------------------------------------------ NFL

def _latest(pattern: str) -> Path | None:
    hits = sorted(p for p in NFL_ENGINE.glob(f"team_profiles/*/sources/{pattern}") if not p.name.endswith(".json"))
    return hits[-1] if hits else None


def nfl_inputs(entries: list[dict], captures=None):
    sys.path.insert(0, str(NFL_ENGINE))
    import nfl_game_logs as nfl  # noqa: E402
    games_path = captures / "games.csv" if captures else _latest("nflverse-games-*.csv")
    if games_path is None:
        return None, {}, None, ["no nflverse games.csv capture found; run update_nfl_data.py first"]
    opener = gzip.open if games_path.suffix == ".gz" else open
    scores = {}
    with opener(games_path, "rt", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("away_score") not in (None, "") and row.get("home_score") not in (None, ""):
                scores[f"{row['gameday']}:{row['away_team']}@{row['home_team']}"] = (
                    float(row["away_score"]), float(row["home_score"]))
    notes, built = [], {}
    props = [e for e in entries if e["market"] == "player_prop"]
    if props:
        seasons = sorted({int(e["slate_date"][:4]) - (1 if e["slate_date"][5:7] < "08" else 0) for e in props})
        pbp = [p for s in seasons if (p := _latest(f"nflverse-pbp-{s}-*.csv*")) is not None]
        if captures:
            pbp = [captures / f"{s}.csv.gz" for s in seasons if (captures / f"{s}.csv.gz").exists()]
        if not pbp:
            notes.append(f"no nflverse play-by-play capture for seasons {seasons}")
        else:
            selectors = sorted({e["selection"].get("log_key") or e["selection"]["player"] for e in props})
            out = nfl.build_logs(pbp, games_path, selectors, postseason=True)
            built = out["players"]
            notes += [w for p in built.values() for w in p.get("warnings", [])]
    source = f"nflverse captures ({games_path.name})"
    return dict(generated_at=datetime.now(timezone.utc).isoformat(), players=built), scores, source, notes


# ------------------------------------------------------------------ run

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", help="Ledger file (default $BET_LEDGER or ledger_data/ledger.jsonl)")
    ap.add_argument("--sport", choices=bl.SPORTS, action="append", help="Default: both")
    ap.add_argument("--through", help="Grade slates on or before this date (default: yesterday, US Eastern)")
    ap.add_argument("--dry-run", action="store_true", help="Show what would be graded; write nothing")
    args = ap.parse_args(argv)
    through = args.through or yesterday_eastern()
    path = bl.ledger_path(args.ledger)
    try:
        with (nullcontext(False) if args.dry_run else transaction(path)) as sync:
            result = grade(args, through, path)
            if sync:
                bl.update_report(path)
            return result
    except (ValueError, SyncError, OSError, subprocess.TimeoutExpired) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2


def grade(args, through, path, *, finals=None, captures=None, complete=()):
    state = bl.fold(bl.read_events(path))
    for sport in args.sport or bl.SPORTS:
        entries = open_singles(state, sport, through)
        if finals is not None:
            entries = [e for e in entries if bl.game_key(e) in finals and
                       (sport != "nfl" or e["market"] != "player_prop" or bl.game_key(e) in complete)]
        print(f"{sport}: {len(entries)} open entries through {through}")
        if not entries:
            continue
        if sport == "nfl" and captures:
            logs, scores, source, notes = nfl_inputs(entries, captures)
        else:
            logs, scores, source, notes = (nba_inputs if sport == "nba" else nfl_inputs)(entries)
        if finals is not None:
            entries = [e for e in entries if scores.get(bl.game_key(e)) == finals[bl.game_key(e)]]
            if not entries:
                print("No matching confirmed final scores. Leaving open.")
                continue
        for n in notes:
            print(f"  note: {n}")
        if logs is None:
            continue
        keys = {bl.game_key(e) for e in entries}
        cli = ["--ledger", str(path), "settle", "--source", source, "--source-at", logs["generated_at"]]
        for key in sorted(keys & set(scores)):
            a, h = scores[key]
            cli += ["--score", f"{key}={a:g}-{h:g}"]
        if args.dry_run:
            print(f"  would settle with {len(keys & set(scores))} final scores and logs for {len(logs['players'])} players")
            continue
        with tempfile.TemporaryDirectory() as tmp:
            lp = Path(tmp) / f"{sport}_logs.json"
            lp.write_text(json.dumps(logs), encoding="utf-8")
            code = bl.main(cli + ["--logs", str(lp)], locked=True, eligible=[e["id"] for e in entries])
        if code:
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main())
