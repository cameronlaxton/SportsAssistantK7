"""Capture Week 6 Monday-night (WAS @ SF) profile evidence without modifying profiles.

Scoped refresh for the two teams playing on October 19, 2026. Same immutable-capture
rules as fetch_week5_sources.py (capture_lib): bytes are never replaced, a failed re-fetch
keeps the previous capture only as an explicit last_known_good, each run's manifest is
saved under its batch id, and the active manifest is replaced atomically.

Usage: python fetch_week6_mnf_sources.py [key ...] [--extra key=url ...]
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import json
import sys
import urllib.request

from capture_lib import is_web, atomic_write_text, batch_id, merge_entry, sha256_bytes, write_capture

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / 'week6-mnf-source-manifest.json'
DATE = datetime.now(timezone.utc).strftime('%Y-%m-%d')
BATCH = batch_id()
REL = 'https://github.com/nflverse/nflverse-data/releases/download'
URLS = {
    'nflverse-pbp': f'{REL}/pbp/play_by_play_2026.csv.gz',
    'ftn-charting': f'{REL}/ftn_charting/ftn_charting_2026.csv',
    'nflverse-games': 'https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv',
    'sumer-offense': 'https://sumersports.com/teams/offensive/',
    'sumer-defense': 'https://sumersports.com/teams/defensive/',
    'sumer-personnel': 'https://sumersports.com/teams/offensive/personnel-tendency/',
    'sumer-qb': 'https://sumersports.com/players/quarterback/',
    'sumer-rb': 'https://sumersports.com/players/running-back/',
    'sumer-wr': 'https://sumersports.com/players/wide-receiver/',
    'sumer-te': 'https://sumersports.com/players/tight-end/',
    'sharp-offensive-line': 'https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/',
    'sharp-defensive-line': 'https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/',
    'sharp-offensive-tendencies': 'https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/',
    'sharp-defensive-tendencies': 'https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/',
    'sharp-coverage': 'https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/',
    'sharp-pace': 'https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/',
    'nfl-injuries': 'https://www.nfl.com/injuries/',
    'nfl-week5': 'https://www.nfl.com/schedules/2026/by-week/week-5',
    'nfl-week6': 'https://www.nfl.com/schedules/2026/by-week/week-6',
    'official-was-week6-injury': 'https://www.commanders.com/news/commanders-vs-49ers-week-6-injury-report-2026',
    'official-was-week6-status': 'https://www.commanders.com/news/game-status-commanders-49ers-week-6',
}
for code, domain in (('SF', '49ers.com'), ('WAS', 'commanders.com')):
    URLS[f'official-{code.lower()}-depth'] = f'https://www.{domain}/team/depth-chart'
    URLS[f'official-{code.lower()}-injuries'] = f'https://www.{domain}/team/injury-report/'
    URLS[f'official-{code.lower()}-coaches'] = f'https://www.{domain}/team/coaches-roster/'


def suffix(key, url):
    if url.endswith('.csv.gz'):
        return '.csv.gz'
    if url.endswith('.csv'):
        return '.csv'
    return '.html'


def fetch(item):
    key, url = item
    entry = dict(key=key, url=url, batch=BATCH)
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=120) as response:
            body = response.read()
            entry['final_url'] = response.url
        entry.update(retrieved_at=datetime.now(timezone.utc).isoformat(), bytes=len(body), sha256=sha256_bytes(body))
        entry['file'] = write_capture(ROOT, f'{key}-{DATE}{suffix(key, url)}', body, BATCH)
        if is_web(entry['file']):
            entry['storage'] = 'memory-only'
        write_capture(ROOT, entry['file'] + '.metadata.json', json.dumps(entry, indent=2).encode('utf-8'), BATCH)
    except Exception as error:
        entry.update(error=str(error), retrieved_at=datetime.now(timezone.utc).isoformat())
    return entry


if __name__ == '__main__':
    build = '--build' in sys.argv
    if build:
        sys.argv.remove('--build')
    args = [a for a in sys.argv[1:]]
    extra = {}
    while '--extra' in args:
        i = args.index('--extra'); k, v = args[i + 1].split('=', 1); extra[k] = v; del args[i:i + 2]
    URLS.update(extra)
    selected = {k: v for k, v in URLS.items() if (not args and not extra) or k in args or k in extra}
    with ThreadPoolExecutor(max_workers=8) as pool:
        records = list(pool.map(fetch, selected.items()))
    old = {r['key']: r for r in json.loads(MANIFEST.read_text(encoding='utf-8'))} if MANIFEST.exists() else {}
    records = [merge_entry(r, old.get(r['key'])) for r in records]
    records = [r for k, r in old.items() if k not in selected] + records
    text = json.dumps(records, indent=2)
    atomic_write_text(ROOT / f'week6-mnf-source-manifest-{BATCH}.json', text)
    atomic_write_text(MANIFEST, text)
    print(json.dumps({'batch': BATCH, 'captured': sum('error' not in r for r in records),
                      'failed': [r for r in records if 'error' in r]}, indent=2))

    if build:
        from build_week6_mnf_refresh import main
        main()
