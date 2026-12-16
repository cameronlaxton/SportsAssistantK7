"""Capture Week 5 source evidence without modifying active profiles.

Captures are immutable: a re-fetch never replaces different bytes (it is stored under a
batch-specific name), a failed re-fetch keeps the previous capture only as an explicit
``last_known_good``, each run's manifest is saved under its batch id, and the active
manifest is replaced atomically.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import json
import urllib.request
import sys
import re
from fetch_profile_sources_oct3 import DOMAINS
from capture_lib import is_web, atomic_write_text, batch_id, merge_entry, resolve_capture, sha256_bytes, write_capture

ROOT = Path(__file__).resolve().parent
DATE = '2026-10-06'
BATCH = batch_id()
URLS = {
    'nflverse-pbp': 'https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_2026.csv',
    'ftn-charting': 'https://github.com/nflverse/nflverse-data/releases/download/ftn_charting/ftn_charting_2026.csv',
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
    'sharp-week4-box': 'https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/',
    'nfl-injuries': 'https://www.nfl.com/injuries/',
    'nfl-week4': 'https://www.nfl.com/schedules/2026/by-week/week-4',
    'nfl-week5': 'https://www.nfl.com/schedules/2026/by-week/week-5',
    'nfl-week6': 'https://www.nfl.com/schedules/2026/by-week/week-6',
    'official-hou-depth-image': 'https://static.clubs.nfl.com/image/upload/texans/tzlxyt90g3ccnnikdguu',
    'official-tb-week5-monday': 'https://www.buccaneers.com/news/buccaneers-cowboys-injury-report-oct-5-week-5-2026',
    'official-dal-october-updates': 'https://www.dallascowboys.com/news/updates-october-2026',
    'official-dal-smith-window': 'https://www.dallascowboys.com/news/cowboys-open-practice-window-for-all-pro-tyler-smith',
    'official-atl-week4-actives': 'https://www.atlantafalcons.com/news/atlanta-falcons-week-4-inactives-vs-new-orleans-saints-on-monday-night-football',
    'nfl-standings': 'https://www.nfl.com/standings/',
    'participation-metadata': 'https://api.github.com/repos/nflverse/nflverse-data/releases/tags/pbp_participation',
}
for code, domain in DOMAINS.items():
    URLS[f'official-{code.lower()}-depth'] = f'https://www.{domain}/team/depth-chart'
    URLS[f'official-{code.lower()}-injuries'] = f'https://www.{domain}/team/injury-report/'
    route = '/team/coaches/' if code == 'CHI' else '/team/coaches-roster/'
    URLS[f'official-{code.lower()}-coaches'] = f'https://www.{domain}{route}'

def fetch(item):
    key, url = item
    suffix = '.csv' if key in ('nflverse-pbp','nflverse-games','ftn-charting') else '.json' if key.endswith('metadata') else '.png' if key.endswith('image') else '.html'
    entry = dict(key=key, url=url, batch=BATCH)
    try:
        request = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=35) as response:
            body = response.read()
            entry['final_url'] = response.url
        entry.update(retrieved_at=datetime.now(timezone.utc).isoformat(), bytes=len(body), sha256=sha256_bytes(body))
        entry['file'] = write_capture(ROOT, f'{key}-{DATE}{suffix}', body, BATCH)
        if is_web(entry['file']):
            entry['storage'] = 'memory-only'
        write_capture(ROOT, entry['file'] + '.metadata.json', json.dumps(entry, indent=2).encode('utf-8'), BATCH)
    except Exception as error:
        entry.update(error=str(error), retrieved_at=datetime.now(timezone.utc).isoformat())
    return entry

def select_sources(urls, args, build, fetched=()):
    """Keys to fetch. Explicit keys win. ``--news`` adds the discovered nfl-news-* pages; with
    ``--build`` the base build inputs (Sumer, Sharp, nflverse, official pages) are fetched too,
    because a same-process build can only read web bodies fetched in this process."""
    keys = [a for a in args if not a.startswith('--')]
    news = '--news' in args
    def wanted(key):
        if key in fetched:
            return False
        if keys:
            return key in keys or (news and key.startswith('nfl-news-'))
        if key.startswith('nfl-news-'):
            return news
        return build or not news
    return {k: v for k, v in urls.items() if wanted(k)}


if __name__ == '__main__':
    build = '--build' in sys.argv
    if build:
        sys.argv.remove('--build')
    if '--news' in sys.argv:
        manifest = [fetch(('nfl-injuries', URLS['nfl-injuries']))]
        content = resolve_capture(manifest, 'nfl-injuries', ROOT).read_text(encoding='utf-8')
        links = list(dict.fromkeys(re.findall(r'href="(/news/[^"?#]+)"', content)))
        URLS.update({f'nfl-news-{i:02d}': 'https://www.nfl.com'+link for i,link in enumerate(links)})
    news_records = manifest if '--news' in sys.argv else []
    selected = select_sources(URLS, sys.argv[1:], build, fetched={r['key'] for r in news_records})
    with ThreadPoolExecutor(max_workers=8) as pool:
        records = news_records + list(pool.map(fetch, selected.items()))
    selected = dict(selected, **{r['key']: r['url'] for r in news_records})
    active = ROOT / 'week5-source-manifest.json'
    old = {r['key']: r for r in json.loads(active.read_text(encoding='utf-8'))} if active.exists() else {}
    records = [merge_entry(r, old.get(r['key'])) for r in records]
    records = [r for k, r in old.items() if k not in selected] + records
    text = json.dumps(records, indent=2)
    atomic_write_text(ROOT / f'week5-source-manifest-{BATCH}.json', text)
    atomic_write_text(active, text)
    print(json.dumps({'batch':BATCH,'captured':sum('error' not in r for r in records),'failed':[r for r in records if 'error' in r]},indent=2))

    if build:
        from build_week5_refresh import main
        main()
