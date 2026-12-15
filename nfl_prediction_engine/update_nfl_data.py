"""
update_nfl_data.py — refresh the free nflverse captures that NFL analyses read.

NFL counterpart of ``nba_reasoning_engine/update_nba_data.py``. It downloads, for one season:

  nflverse-pbp-<season>-<date>.csv.gz   nflverse play-by-play (GitHub release asset)
  nflverse-games-<date>.csv             nflverse schedule/results/lines (nfldata games.csv)
  ftn-charting-<date>.csv               FTN charting via nflverse (optional; lags play-by-play)

into ``team_profiles/<season>/sources/`` under the capture_lib rules: bytes are never replaced
(a same-day re-fetch with new content gets a batch suffix), each file gets a
``<file>.metadata.json`` with URL, retrieval time, size and SHA-256 (read by nfl_game_logs.py),
and ``nflverse-source-manifest.json`` records the latest capture per key plus a coverage report.
A failed fetch is recorded with the error and the previous capture kept only as an explicit
``last_known_good``. Older captures are never deleted.

Coverage compares games.csv (games with a final score) with the games present in
play-by-play, week by week, so a caller can tell which weeks are complete. Games without a
result (for example tonight's Monday game) are reported as pending, not as zero.

After a successful capture it regenerates the team data pages (``team_profiles/<season>/data/``)
with nfl_team_data.py. The written six-section profiles are not touched: those also need
provider tables, depth charts and injury reports (see team_profiles/INSTRUCTIONAL-GUIDE.md).

Usage
-----
    python update_nfl_data.py                  # current season (season of today's date)
    python update_nfl_data.py --season 2026
    python update_nfl_data.py --no-ftn         # skip FTN charting
    python update_nfl_data.py --dry-run        # fetch and report coverage, write nothing
    python update_nfl_data.py --no-pages       # captures only; skip the team data pages
"""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ENGINE_ROOT = Path(__file__).resolve().parent
PROFILES_ROOT = ENGINE_ROOT / "team_profiles"
REL = "https://github.com/nflverse/nflverse-data/releases/download"
GAMES_URL = "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv"
MANIFEST_NAME = "nflverse-source-manifest.json"
TIMEOUT_S = 120
USER_AGENT = "betting-kb-nfl-updater/1.0"

Fetch = Callable[[str], tuple[bytes, str]]


def _capture_lib(sources_dir: Path):
    """capture_lib lives with the season's sources (it is shared by the profile tooling)."""
    lib_dir = PROFILES_ROOT / "2026" / "sources"
    for candidate in (sources_dir, lib_dir):
        if (candidate / "capture_lib.py").exists():
            if str(candidate) not in sys.path:
                sys.path.insert(0, str(candidate))
            break
    import capture_lib  # noqa: PLC0415
    return capture_lib


def default_season(today: datetime | None = None) -> int:
    """NFL season label: January–February games belong to the previous year's season."""
    today = today or datetime.now(timezone.utc)
    return today.year if today.month >= 3 else today.year - 1


def targets(season: int, *, ftn: bool = True) -> list[dict]:
    out = [dict(key=f"nflverse-pbp-{season}", url=f"{REL}/pbp/play_by_play_{season}.csv.gz",
                stem=f"nflverse-pbp-{season}", suffix=".csv.gz", required=True),
           dict(key="nflverse-games", url=GAMES_URL, stem="nflverse-games", suffix=".csv", required=True)]
    if ftn:
        out.append(dict(key="ftn-charting", url=f"{REL}/ftn_charting/ftn_charting_{season}.csv",
                        stem="ftn-charting", suffix=".csv", required=False))
    return out


def http_fetch(url: str) -> tuple[bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
        return resp.read(), resp.geturl()


def public_url(url: str) -> str:
    """Drop query strings: GitHub release redirects carry short-lived signed tokens."""
    parts = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


# --------------------------------------------------------------------------------------
# Coverage
# --------------------------------------------------------------------------------------

def _rows(body: bytes, gz: bool):
    text = gzip.decompress(body) if gz else body
    return csv.DictReader(io.StringIO(text.decode("utf-8-sig")))


def coverage(pbp_body: bytes, games_body: bytes, season: int) -> dict:
    """Week-by-week: scheduled, final (score present), and present in play-by-play."""
    pbp_games = defaultdict(set)
    for row in _rows(pbp_body, gz=True):
        if row.get("game_id"):
            pbp_games[row["game_id"]].add(row.get("week"))
    weeks: dict[str, dict] = {}
    pending, missing = [], []
    for row in _rows(games_body, gz=False):
        if str(row.get("season")) != str(season):
            continue
        wk = weeks.setdefault(row["week"], dict(game_type=row.get("game_type"), scheduled=0, final=0,
                                                in_pbp=0, last_gameday=None))
        wk["scheduled"] += 1
        final = row.get("result") not in (None, "", "NA")
        wk["final"] += final
        in_pbp = row["game_id"] in pbp_games
        wk["in_pbp"] += in_pbp
        if final and not in_pbp:
            missing.append(row["game_id"])
        if not final and row.get("gameday"):
            pending.append(dict(game_id=row["game_id"], week=row["week"], gameday=row["gameday"]))
        if final:
            wk["last_gameday"] = max(filter(None, [wk["last_gameday"], row.get("gameday")]))
    for wk in weeks.values():
        wk["complete"] = wk["scheduled"] > 0 and wk["final"] == wk["scheduled"] == wk["in_pbp"]
    order = sorted(weeks, key=int)
    complete = [w for w in order if weeks[w]["complete"]]
    started = [w for w in order if weeks[w]["final"] > 0]
    pending_started = [p for p in pending if p["week"] in started]
    return dict(season=season, weeks={w: weeks[w] for w in order},
                latest_complete_week=int(complete[-1]) if complete else None,
                latest_week_with_results=int(started[-1]) if started else None,
                final_games_missing_from_pbp=sorted(missing),
                pending_in_started_weeks=pending_started)


# --------------------------------------------------------------------------------------
# Capture
# --------------------------------------------------------------------------------------

def capture_all(season: int, sources_dir: Path, *, fetch: Fetch | None = None, ftn: bool = True,
                now: datetime | None = None, dry_run: bool = False) -> dict:
    lib = _capture_lib(sources_dir)
    fetch = fetch or http_fetch
    fixed_clock = now is not None
    now = now or datetime.now(timezone.utc)
    batch = lib.batch_id(now)
    date = now.strftime("%Y-%m-%d")
    manifest_path = sources_dir / MANIFEST_NAME
    previous = {}
    if manifest_path.exists():
        previous = {e["key"]: e for e in lib.load_json(manifest_path).get("captures", [])}
    entries, bodies, errors = [], {}, []
    for t in targets(season, ftn=ftn):
        retrieved = (now if fixed_clock else datetime.now(timezone.utc)).isoformat()
        try:
            body, final_url = fetch(t["url"])
            if not body:
                raise ValueError("empty response")
            if t["suffix"] == ".csv.gz":
                gzip.decompress(body)  # a truncated download fails here, inside the error boundary
        except Exception as error:  # noqa: BLE001 - every failure is recorded, never hidden
            entry = lib.merge_entry(dict(key=t["key"], url=t["url"], batch=batch, retrieved_at=retrieved,
                                         error=f"{type(error).__name__}: {error}"), previous.get(t["key"]))
            entries.append(entry)
            errors.append(dict(key=t["key"], required=t["required"], error=entry["error"]))
            continue
        bodies[t["key"]] = body
        entry = dict(key=t["key"], url=t["url"], batch=batch, final_host=urllib.parse.urlsplit(final_url).netloc,
                     retrieved_at=retrieved, bytes=len(body), sha256=lib.sha256_bytes(body))
        if not dry_run:
            name = lib.write_capture(sources_dir, f"{t['stem']}-{date}{t['suffix']}", body, batch)
            entry["file"] = name
            meta = sources_dir / f"{name}.metadata.json"
            if not meta.exists():
                lib.atomic_write_text(meta, json.dumps(dict(entry, url=public_url(t["url"])), indent=2) + "\n")
        entries.append(entry)
    fetched = {e["key"] for e in entries}
    for key, old in previous.items():  # targets skipped this run (e.g. --no-ftn) keep their record
        if key not in fetched:
            entries.append(dict(old, skipped_in_batch=batch))
    cov = None
    pbp_key = f"nflverse-pbp-{season}"
    if pbp_key in bodies and "nflverse-games" in bodies:
        try:
            cov = coverage(bodies[pbp_key], bodies["nflverse-games"], season)
        except Exception as error:  # noqa: BLE001 - malformed data is reported, not hidden
            errors.append(dict(key="coverage", required=True, error=f"{type(error).__name__}: {error}"))
    result = dict(season=season, batch=batch, generated_at=now.isoformat(), captures=entries,
                  coverage=cov, errors=errors)
    if not dry_run:
        lib.atomic_write_text(manifest_path, json.dumps(result, indent=2) + "\n")
    return result


def summary(result: dict) -> str:
    lines = [f"nflverse capture batch {result['batch']} (season {result['season']})"]
    for e in result["captures"]:
        if "error" in e:
            keep = e.get("last_known_good", {}).get("file")
            lines.append(f"  FAILED {e['key']}: {e['error']}" + (f" (last good: {keep})" if keep else ""))
        else:
            lines.append(f"  {e['key']}: {e.get('file', '(dry run)')} {e['bytes']:,} bytes sha256 {e['sha256'][:12]}")
    cov = result.get("coverage")
    if cov:
        lines.append(f"  latest complete week: {cov['latest_complete_week']}; "
                     f"latest week with results: {cov['latest_week_with_results']}")
        for p in cov["pending_in_started_weeks"]:
            lines.append(f"  pending (no final score yet): {p['game_id']} on {p['gameday']}")
        if cov["final_games_missing_from_pbp"]:
            lines.append("  final but missing from play-by-play: " + ", ".join(cov["final_games_missing_from_pbp"]))
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--season", type=int, default=default_season())
    ap.add_argument("--no-ftn", action="store_true", help="skip FTN charting")
    ap.add_argument("--dry-run", action="store_true", help="fetch and report coverage; write nothing")
    ap.add_argument("--no-pages", action="store_true", help="skip regenerating team data pages")
    args = ap.parse_args(argv)
    sources_dir = PROFILES_ROOT / str(args.season) / "sources"
    if not args.dry_run:
        sources_dir.mkdir(parents=True, exist_ok=True)
    result = capture_all(args.season, sources_dir, ftn=not args.no_ftn, dry_run=args.dry_run)
    print(summary(result))
    failed = any(e["required"] for e in result["errors"])
    if not (failed or args.dry_run or args.no_pages):
        files = {e["key"]: sources_dir / e["file"] for e in result["captures"] if "error" not in e and "file" in e and "skipped_in_batch" not in e}
        import nfl_team_data  # noqa: PLC0415
        data = nfl_team_data.build(files[f"nflverse-pbp-{args.season}"], files["nflverse-games"], args.season,
                                   files.get("ftn-charting"))
        written = nfl_team_data.write_pages(data, sources_dir.parent)
        print(f"  team data pages: {len(written)} written to {written[0].parent}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
