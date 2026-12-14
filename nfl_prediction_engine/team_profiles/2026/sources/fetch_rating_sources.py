"""Capture the free nflverse files behind the team-strength ratings.

* play_by_play_2024 / 2025: prior seasons. 2025 builds the 2026 prior; 2024 is used only to
  fit and test how much of a season carries into the next (2024 prior -> 2025 games).
* nfldata games.csv: schedule, results and nflverse closing lines (spread_line, total_line),
  used to check completeness and to validate against the market.
* play_by_play_2026: the current season. Once captured here, team_ratings_build.py uses it
  instead of week5-source-manifest.json's nflverse-pbp.

Same capture rules as fetch_week5_sources.py (capture_lib): bytes are never replaced, a
failed re-fetch keeps the previous capture as last_known_good, and the manifest is atomic.
Usage: python fetch_rating_sources.py [key ...]
Weekly refresh (after Monday night): python fetch_rating_sources.py nflverse-pbp-2026 nflverse-games
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import json
import sys
import urllib.request

from capture_lib import atomic_write_text, batch_id, merge_entry, sha256_bytes, write_capture

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / 'ratings-source-manifest.json'
DATE = datetime.now(timezone.utc).strftime('%Y-%m-%d')
BATCH = batch_id()
RELEASES = 'https://github.com/nflverse/nflverse-data/releases/download'
URLS = {
    'nflverse-pbp-2024': (f'{RELEASES}/pbp/play_by_play_2024.csv.gz', '.csv.gz'),
    'nflverse-pbp-2025': (f'{RELEASES}/pbp/play_by_play_2025.csv.gz', '.csv.gz'),
    'nflverse-pbp-2026': (f'{RELEASES}/pbp/play_by_play_2026.csv.gz', '.csv.gz'),
    'nflverse-games': ('https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv', '.csv'),
}


def fetch(item):
    key, (url, suffix) = item
    entry = dict(key=key, url=url, batch=BATCH)
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=120) as response:
            body = response.read()
        entry.update(retrieved_at=datetime.now(timezone.utc).isoformat(), bytes=len(body),
                     sha256=sha256_bytes(body))
        entry['file'] = write_capture(ROOT, f'{key}-{DATE}{suffix}', body, BATCH)
        write_capture(ROOT, entry['file'] + '.metadata.json', json.dumps(entry, indent=2).encode('utf-8'), BATCH)
    except Exception as error:
        entry.update(error=str(error), retrieved_at=datetime.now(timezone.utc).isoformat())
    return entry


if __name__ == '__main__':
    selected = {k: v for k, v in URLS.items() if not sys.argv[1:] or k in sys.argv[1:]}
    with ThreadPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(fetch, selected.items()))
    old = {r['key']: r for r in json.loads(MANIFEST.read_text(encoding='utf-8'))} if MANIFEST.exists() else {}
    records = [merge_entry(r, old.get(r['key'])) for r in records]
    records = [r for k, r in old.items() if k not in selected] + records
    text = json.dumps(records, indent=2)
    atomic_write_text(ROOT / f'ratings-source-manifest-{BATCH}.json', text)
    atomic_write_text(MANIFEST, text)
    print(json.dumps({'batch': BATCH, 'captured': [r['file'] for r in records if 'error' not in r],
                      'failed': [r for r in records if 'error' in r]}, indent=2))
