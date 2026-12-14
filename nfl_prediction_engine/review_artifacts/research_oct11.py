import csv,gzip,json,hashlib,sys
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime,timedelta,timezone
R=Path.cwd();E=R/'nfl_prediction_engine';S=E/'team_profiles/2026/sources';out=E/'review_artifacts/2026-10-11-det-ari-sf-sea';sys.path.insert(0,str(E))
from prop_research import report_from_dict,render_report
players={'00-0033106':('Jared Goff','DET'),'00-0036963':('Amon-Ra St. Brown','DET'),'00-0039065':('Sam LaPorta','DET'),'00-0037744':('Trey McBride','ARI'),'00-0038543':('Jaxon Smith-Njigba','SEA'),'00-0033280':('Christian McCaffrey','SF'),'00-0039139':('Jahmyr Gibbs','DET'),'00-0038559':('Michael Wilson','ARI')}
logs=defaultdict(dict); source_records=[]; qbs=defaultdict(Counter)
def num(r,k):return float(r.get(k) or 0)
for year,fname in [(2025,'nflverse-pbp-2025-2026-10-11.csv.gz'),(2026,'nflverse-pbp-2026-10-06.csv')]:
 p=S/fname; meta=json.loads((S/(fname+'.metadata.json')).read_text()); assert hashlib.sha256(p.read_bytes()).hexdigest()==meta['sha256']; source_records.append({k:meta[k] for k in ['url','file','sha256','retrieved_at']})
 op=gzip.open if fname.endswith('.gz') else open
 with op(p,'rt',encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   if r['season_type'] not in ['REG','POST'] or r['play_type']=='no_play' or num(r,'two_point_attempt')==1:continue
   gid=r['game_id']; team=r['posteam']; validpass=num(r,'pass_attempt')==1 and num(r,'sack')!=1
   if year==2026 and team=='SEA' and validpass:qbs[gid][r['passer_player_name']]+=1
   ids={r.get(t+'_player_id') for t in ['receiver','passer','rusher']}&players.keys()
   for pid in ids:
    if gid not in logs[pid]:
     logs[pid][gid]={'game_id':gid,'date':r['game_date'],'season':year,'team':team,'season_type':r['season_type'],'week':int(r['week']),'stats':dict(receptions=0,receiving_yards=0,targets=0,rushing_attempts=0,rushing_yards=0,passing_attempts=0,passing_completions=0,passing_yards=0),'source':fname}
    st=logs[pid][gid]['stats']
    if r.get('receiver_player_id')==pid and validpass:
     st['targets']+=1;st['receptions']+=int(num(r,'complete_pass'));st['receiving_yards']+=num(r,'receiving_yards')
    if r.get('rusher_player_id')==pid and num(r,'rush_attempt')==1:
     st['rushing_attempts']+=1;st['rushing_yards']+=num(r,'rushing_yards')
    if r.get('passer_player_id')==pid and validpass:
     st['passing_attempts']+=1;st['passing_completions']+=int(num(r,'complete_pass'));st['passing_yards']+=num(r,'passing_yards')
print('Seattle pass attempts by actual PBP',dict(qbs))
now=datetime.now(timezone.utc).isoformat(); reports=[]
for pid,(name,team) in players.items():
 gl=sorted(logs[pid].values(),key=lambda g:(g['date'],g['game_id']))
 print('\n'+name)
 for g in gl[-10:]:print(g['game_id'],g['stats'])
 current_role='2026 '+team+' featured role; QB per game'
 games=[]
 for g in gl:
  role=current_role
  if g['season']==2025:role='2025 historical role; different personnel/coaching may apply'
  elif team=='SEA':role='2026 SEA featured receiver with Darnold full start' if g['week']>=3 else '2026 SEA featured receiver; Lock or mixed QB'
  done=(datetime.fromisoformat(g['date'])+timedelta(days=2)).replace(tzinfo=timezone.utc).isoformat()
  games.append({'game_id':g['game_id'],'completed_at':done,'season':g['season'],'role':role,'stats':g['stats'],'evidence':{'ref':str(S/g['source']),'kind':'observed','as_of':next(m['retrieved_at'] for m in source_records if m['file']==g['source']),'note':'Derived official stat events from immutable nflverse PBP; no-play and two-point rows excluded, sacks excluded from attempts. completed_at is conservative end-of-next-day bound, not actual end time. Participation established by a recorded offensive event; targetless appearances cannot be inferred solely from PBP.'}})
 if team=='SEA':current_role='2026 SEA featured receiver with Darnold full start'
 specs=[('receptions',[3,4,5,6,7,8]),('receiving_yards',[40,50,60,70,80,90,100])]
 if name=='Jared Goff':specs=[('passing_completions',[20,23,24,25,26,27]),('passing_yards',[225,250,275,280,300])]
 if name in ['Jahmyr Gibbs','Christian McCaffrey']:specs += [('rushing_yards',[40,50,60,70,80,90,100])]
 for stat,thresholds in specs:
  data={'player':name,'stat':stat,'season':2026,'current_role':current_role,'as_of':now,'games':games,'thresholds':thresholds}
  reports.append(data)
(out/'research_input.json').write_text(json.dumps({'reports':reports},indent=2))
res=[report_from_dict(d) for d in reports]
(out/'prop_research.json').write_text(json.dumps({'reports':res},indent=2))
(out/'prop_research.md').write_text('\n\n'.join(render_report(d) for d in res),encoding='utf-8')
(out/'stat_sources.json').write_text(json.dumps(source_records,indent=2))
j=json.loads((E/'team_profiles/2026/ratings/projections-2026-week5.json').read_text()); print('\nRating projections')
for g in j['games']:
 if g.get('away') in ['DET','SF']:print(json.dumps(g,indent=2))
