"""update_nfl_data.py: refresh the free nflverse captures that the NFL tools read.

The NFL counterpart of nba_reasoning_engine/update_nba_data.py for the raw inputs. It downloads
the current season's nflverse play-by-play release and the nflverse schedule (games.csv), and
saves each as a dated capture with a metadata file (source URL, retrieval time, bytes, sha256)
in ``team_profiles/<season>/sources/``, the layout nfl_game_logs.py and team_ratings_build.py
already read. A capture whose bytes match the newest existing capture of the same kind is not
saved again, so a weekly run during a bye-free week costs nothing.

Usage
-----
    python update_nfl_data.py                  # season 2026, today's date in the file names
    python update_nfl_data.py --season 2026 --dry-run

Network: two HTTPS GETs to github.com / raw.githubusercontent.com. No paid sources.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
PBP_URL = "https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{season}.csv.gz"
GAMES_URL = "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv"
TIMEOUT_S = 120

Fetcher = Callable[[str], bytes]


def http_get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "SportsAssistantK7-nfl-updater"})
    with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
        return response.read()


def captures(season: int) -> list[tuple[str, str, str]]:
    """(key, url, file-name pattern) for each capture; the pattern takes the date."""
    return [
        ("nflverse-pbp", PBP_URL.format(season=season), f"nflverse-pbp-{season}-{{date}}.csv.gz"),
        ("nflverse-games", GAMES_URL, "nflverse-games-{date}.csv"),
    ]


def newest_sha(sources: Path, key: str, pattern: str) -> str | None:
    """sha256 of the newest earlier capture of this kind, from its metadata file."""
    prefix = pattern.split("{date}")[0]
    metas = sorted(sources.glob(prefix + "*.metadata.json"))
    for meta in reversed(metas):
        try:
            doc = json.loads(meta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if doc.get("key") == key and doc.get("sha256"):
            return doc["sha256"]
    return None


def update(season: int, sources: Path, fetch: Fetcher = http_get, now: datetime | None = None,
           dry_run: bool = False) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    stamp = now.astimezone().strftime("%Y-%m-%d")
    results = []
    for key, url, pattern in captures(season):
        body = fetch(url)
        if not body:
            raise SystemExit(f"{key}: empty response from {url}; nothing written")
        sha = hashlib.sha256(body).hexdigest()
        name = pattern.format(date=stamp)
        result = {"key": key, "url": url, "retrieved_at": now.isoformat(), "bytes": len(body),
                  "sha256": sha, "file": name}
        if sha == newest_sha(sources, key, pattern):
            result["status"] = "unchanged"
        elif dry_run:
            result["status"] = "would write"
        else:
            sources.mkdir(parents=True, exist_ok=True)
            (sources / name).write_bytes(body)
            meta = {k: result[k] for k in ("key", "url", "retrieved_at", "bytes", "sha256", "file")}
            (sources / (name + ".metadata.json")).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
            result["status"] = "written"
        results.append(result)
    return results


def main(argv: list[str] | None = None, fetch: Fetcher = http_get) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--season", type=int, default=2026)
    parser.add_argument("--sources", type=Path, default=None,
                        help="Capture folder (default team_profiles/<season>/sources).")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    sources = args.sources or HERE / "team_profiles" / str(args.season) / "sources"
    for r in update(args.season, sources, fetch=fetch, dry_run=args.dry_run):
        print(f"{r['status']:>11}  {r['file']}  {r['bytes']:,} bytes  sha256 {r['sha256'][:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
