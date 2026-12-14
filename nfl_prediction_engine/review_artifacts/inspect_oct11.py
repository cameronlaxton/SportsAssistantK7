import csv,gzip,json,hashlib,sys
from pathlib import Path
from collections import defaultdict
R=Path.cwd(); E=R/'nfl_prediction_engine'; S=E/'team_profiles/2026/sources'
sys.path.insert(0,str(E))
import numpy,scipy
print('Runtime',sys.executable)
release=json.loads((E/'team_profiles/2026/active-release.json').read_text())
slugs=['detroit-lions','arizona-cardinals','san-francisco-49ers','seattle-seahawks']
ledger=[]
for entry in release['files']:
 if any(entry['file'].endswith(s+x) for s in slugs for x in ['.md','.json']):
  p=E/'team_profiles'/entry['file']; h=hashlib.sha256(p.read_bytes()).hexdigest(); assert h==entry['sha256'],str(p)
  ledger.append({'path':str(p.relative_to(R)),'sha256':h,'mtime':p.stat().st_mtime})
for f,k in [('week5-source-manifest.json','source_manifest_sha256'),('week5-refresh-evidence.json','evidence_sha256')]:
 assert hashlib.sha256((S/f).read_bytes()).hexdigest()==release[k]
print('Release hashes OK',release['released_at'])
for slug in slugs:
 j=json.loads((E/'team_profiles/2026'/f'{slug}.json').read_text()); print(slug,'JSON keys',list(j));
 break
j=json.loads((E/'team_profiles/2026/ratings/projections-2026-week5.json').read_text()); print('Projection keys',list(j)); print(str(j)[:700])
manifest=json.loads((S/'week5-source-manifest.json').read_text()); print('Source keys',[(v['key'],v['file']) for v in manifest if any(x in v['key'] for x in ['pbp','player','snap','injur'])])
p=S/'nflverse-pbp-2026-10-06.csv'
assert hashlib.sha256(p.read_bytes()).hexdigest()==next(v['sha256'] for v in manifest if v['key']=='nflverse-pbp')
with p.open(encoding='utf-8-sig',newline='') as f:
 reader=csv.DictReader(f); print('Relevant columns',[k for k in reader.fieldnames if any(s in k for s in ['receiver','rusher','passer','complete_pass','no_play','game_date','game_id','td','yards','attempt'])]); rows=list(reader)
for team in ['DET','ARI','SF','SEA']:
 rr=[r for r in rows if r['posteam']==team]; names=defaultdict(int)
 for r in rr:
  for typ in ['passer','receiver','rusher']:
   name=r.get(typ+'_player_name'); pid=r.get(typ+'_player_id')
   if name:names[(name,pid)]+=1
 print(team,sorted(names.items(),key=lambda x:-x[1])[:18])
out=E/'review_artifacts/2026-10-11-det-ari-sf-sea';out.mkdir(parents=True,exist_ok=True)
(out/'file_ledger.json').write_text(json.dumps({'released_at':release['released_at'],'files':ledger},indent=2))
