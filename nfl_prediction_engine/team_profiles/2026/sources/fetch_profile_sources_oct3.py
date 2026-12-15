"""Capture public official coaching and depth-chart pages without changing profiles."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parent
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
            # Keep only attribution and integrity metadata.
            results.append(dict(team=code, kind=kind, url=url, final_url=final_url, file=filename, storage='memory-only',
                                retrieved_at=datetime.now(timezone.utc).isoformat(),
                                sha256=hashlib.sha256(body).hexdigest(), bytes=len(body)))
        except Exception as error:
            results.append(dict(team=code, kind=kind, url=url, error=str(error)))
    return results

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=8) as pool:
        records = [r for result in pool.map(fetch, DOMAINS.items()) for r in result]
    (ROOT / 'official-pages-2026-10-03.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
    print(json.dumps([dict(team=r['team'],kind=r['kind'],error=r.get('error')) for r in records]))
