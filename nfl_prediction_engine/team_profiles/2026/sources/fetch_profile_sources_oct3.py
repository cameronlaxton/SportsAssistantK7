"""Capture public official coaching and depth-chart pages without changing profiles."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import sys
import urllib.request

from capture_lib import batch_id, write_capture

ROOT = Path(__file__).resolve().parent
BATCH = batch_id()
DOMAINS = dict(zip(
    'ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LV LAC LA MIA MIN NE NO NYG NYJ PHI PIT SF SEA TB TEN WAS'.split(),
    'azcardinals.com atlantafalcons.com baltimoreravens.com buffalobills.com panthers.com chicagobears.com bengals.com clevelandbrowns.com dallascowboys.com denverbroncos.com detroitlions.com packers.com houstontexans.com colts.com jaguars.com chiefs.com raiders.com chargers.com therams.com miamidolphins.com vikings.com patriots.com neworleanssaints.com giants.com newyorkjets.com philadelphiaeagles.com steelers.com 49ers.com seahawks.com buccaneers.com tennesseetitans.com commanders.com'.split()))

def fetch(item):
    code, domain = item
    results = []
    for kind, route in [('coaches', '/team/coaches-roster/'), ('depth', '/team/depth-chart')]:
        url = f'https://www.{domain}{route}'
        filename = f'official-{code.lower()}-{kind}-2026-10-03.html'
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(request, timeout=25) as response:
                body = response.read()
                final_url = response.url
            # Register the body in capture_lib's in-process cache (HTML never touches disk) so a
            # build in the same process can read it through page_for; disk keeps only metadata.
            filename = write_capture(ROOT, filename, body, BATCH)
            results.append(dict(team=code, kind=kind, url=url, final_url=final_url, file=filename, storage='memory-only',
                                retrieved_at=datetime.now(timezone.utc).isoformat(),
                                sha256=hashlib.sha256(body).hexdigest(), bytes=len(body)))
        except Exception as error:
            results.append(dict(team=code, kind=kind, url=url, error=str(error)))
    return results

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    with ThreadPoolExecutor(max_workers=8) as pool:
        records = [r for result in pool.map(fetch, DOMAINS.items()) for r in result]
    (ROOT / 'official-pages-2026-10-03.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
    print(json.dumps([dict(team=r['team'],kind=r['kind'],error=r.get('error')) for r in records]))
    if '--build' in argv:
        # Same process: the pages fetched above are still in capture_lib's memory cache.
        from build_oct3_refresh import main as build
        build()


if __name__ == '__main__':
    main()
