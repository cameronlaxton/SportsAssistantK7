"""Build Week 5 evidence from immutable, dated source captures (no profile writes).

Every capture is resolved through week5-source-manifest.json and its bytes/SHA-256 are
verified before use; a failed or missing required capture stops the build instead of
reading whatever file happens to carry the expected name.
"""
from __future__ import annotations
from collections import defaultdict, Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
from statistics import mean
import argparse
import csv
import html
import json
import re
from build_oct3_refresh import table_rows, text_lines, clean, num, CODES
from build_pfr_week1_2 import normalized_name
from capture_lib import atomic_write_text, load_json, resolve_capture
from fetch_profile_sources_oct3 import DOMAINS
from reconcile_week2 import TEAMS, CODE

ROOT = Path(__file__).resolve().parent
DATE = '2026-10-06'
ET = timezone(timedelta(hours=-4))
BY_CODE = {c: name for name, slug in TEAMS.items() for c in [CODES[slug]]}
MANIFEST = load_json(ROOT / 'week5-source-manifest.json')

# Captures the build and apply steps consume. Anything else in the manifest is context:
# it must still verify if present, but a failed fetch of it is reported, not fatal.
REQUIRED_CAPTURES = ({'nflverse-pbp', 'ftn-charting', 'nfl-injuries', 'official-tb-week5-monday',
                      'official-dal-smith-window', 'official-dal-october-updates', 'official-atl-week4-actives',
                      'nfl-week4', 'nfl-week5', 'nfl-week6'}
                     | {f'sumer-{k}' for k in ('offense', 'defense', 'personnel', 'qb', 'rb', 'wr', 'te')}
                     | {f'sharp-{k}' for k in ('offensive-line', 'defensive-line', 'offensive-tendencies',
                                               'defensive-tendencies', 'coverage')}
                     | {f'official-{c.lower()}-{kind}' for c in DOMAINS for kind in ('depth', 'coaches')}
                     | {f'nfl-news-{n}' for n in ('00', '01', '02', '03', '08', '12', '13', '14', '15', '21')})


def capture(key):
    return resolve_capture(MANIFEST, key, ROOT)


def read(key):
    return capture(key).read_text(encoding='utf-8')

def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values(): yield from walk(child)
    elif isinstance(value, list):
        for child in value: yield from walk(child)

def nfl_objects(key):
    chunks = []
    for raw in re.findall(r'self\.__next_f\.push\((\[.*?\])\)</script>', read(key)):
        try:
            a = json.loads(raw)
            if isinstance(a[1],str): chunks.append(a[1])
        except (ValueError, IndexError): pass
    for line in ''.join(chunks).splitlines():
        try: yield from walk(json.loads(line.split(':',1)[1]))
        except (ValueError, IndexError): pass

def schedule(week):
    result = {}
    for o in nfl_objects(f'nfl-week{week}'):
        if o.get('season') != 2026 or o.get('seasonType') != 'REG' or o.get('week') != week or 'venue' not in o or 'homeTeam' not in o: continue
        assert isinstance(o['homeTeam'],dict) and isinstance(o['awayTeam'],dict)
        when = datetime.fromisoformat(o['time'].replace('Z','+00:00')).astimezone(ET)
        result[o['id']] = dict(id=o['id'],away=o['awayTeam']['fullName'],home=o['homeTeam']['fullName'],
            time_utc=o['time'],local_date=when.date().isoformat(),local_time=when.strftime('%I:%M %p').lstrip('0'),
            venue=o['venue'],international=o['international'],neutral_site=o['neutralSite'],status=o['status'],summary=o.get('summary'))
    assert len(result) == (16 if week==4 else 15 if week==5 else len(result))
    teams=[n for e in result.values() for n in (e['away'],e['home'])]
    assert len(teams)==len(set(teams)) and set(teams)<=set(TEAMS)
    return list(result.values())

def sumer_table(key):
    rows = table_rows(read('sumer-'+key))
    return {re.sub(r'^\d+\s*\.\s*','',r[0]):r for r in rows if len(r)>6 and r[1]=='2026'}

def rank(rows, index, team, higher):
    value=float(rows[team][index].rstrip('%'))
    vals=[float(r[index].rstrip('%')) for r in rows.values()]
    ahead=sum(v>value if higher else v<value for v in vals)
    return f"{'T-' if vals.count(value)>1 else ''}{ahead+1}/32"

def player_tables():
    result = {}
    for position in ('qb','rb','wr','te'):
        for raw in re.findall(r'<tr\b[^>]*>(.*?)</tr>',read('sumer-'+position),re.S):
            cells=table_rows('<tr>'+raw+'</tr>')[0]
            first=re.search(r'<td\b[^>]*>(.*?)</td>',raw,re.S)
            if not first:continue
            name=re.search(r'<span[^>]*class="hidden md:inline[^"\n]*"[^>]*>(.*?)</span>',first[1],re.S)
            if not name:continue
            name=clean(name[1])
            name={'Chigoziem Okonkwo':'Chig Okonkwo'}.get(name,name)
            label=re.sub(r'^\d+\s*','',cells[0])
            team=next((n for n,c in CODE.items() if label.startswith(c+' ')),None)
            if not team:continue
            key=(CODES[TEAMS[team]],normalized_name(name))
            if key in result:
                assert result[key]['cells']==cells,(position,key,'conflicting duplicate')
                continue
            result[key]=dict(name=name,team=team,position=position.upper(),cells=cells)
    assert all(any(r['position']==p for r in result.values()) for p in ('QB','RB','WR','TE'))
    return result

def game_rates(rows):
    live=[r for r in rows if r['play_type'] in ('pass','run') and r['qb_kneel']!='1' and r['qb_spike']!='1' and r['two_point_attempt']!='1' and r['play_deleted']!='1' and num(r,'epa') is not None]
    passed=[r for r in live if r['qb_dropback']=='1' or r['pass']=='1']
    ran=[r for r in live if r['play_type']=='run' and r['qb_scramble']!='1']
    return dict(epa_play=mean(num(r,'epa') for r in live),success=100*mean(num(r,'epa')>0 for r in live),
        pass_epa=mean(num(r,'epa') for r in passed) if passed else None,pass_n=len(passed),
        run_epa=mean(num(r,'epa') for r in ran) if ran else None,run_n=len(ran),
        plays=len(live),turnovers=sum(r['interception']=='1' or r['fumble_lost']=='1' for r in live))

def main(out_dir=ROOT):
    rows=list(csv.DictReader(capture('nflverse-pbp').open(encoding='utf-8')))
    rows=[r for r in rows if r['season']=='2026' and r['season_type']=='REG' and r['week'] in ('1','2','3','4')]
    assert len({(r['game_id'],r['play_id']) for r in rows})==len(rows)
    games=defaultdict(list)
    for r in rows:games[r['game_id']].append(r)
    assert len(games)==64 and Counter(g.split('_')[1] for g in games)==dict.fromkeys(('01','02','03','04'),16)
    off,defense=sumer_table('offense'),sumer_table('defense')
    assert set(off)==set(defense)==set(TEAMS)
    personnel=defaultdict(dict); samples={}; personnel_issues=[]
    for r in table_rows(read('sumer-personnel')):
        if len(r)<6 or r[1]!='2026':continue
        name=re.sub(r'^\d+\s*\.\s*','',r[0]); samples[name]=int(r[3])
        rate=float(r[5].rstrip('%')); expected=100*int(r[4])/int(r[3])
        valid=abs(rate-expected)<=0.011
        if not valid:personnel_issues.append(dict(team=name,group=r[2],published=rate,calculated=expected))
        if r[2] in ('11','12','13'):personnel[name][r[2]]=r[5] if valid else 'UNVERIFIED'
    assert set(samples)==set(TEAMS)
    for team in TEAMS:
        assert abs(float(off[team][3])/samples[team]-float(off[team][2]))<=.011,(team,'EPA/sample mismatch')
    sharp={}
    for key in ('offensive-line','defensive-line','offensive-tendencies','defensive-tendencies','coverage'):
        sharp[key]={r[0]:r[1:] for r in table_rows(read('sharp-'+key)) if r and r[0] in TEAMS}
        assert len(sharp[key])==32
    ftn_rows=list(csv.DictReader(capture('ftn-charting').open(encoding='utf-8')))
    ftn={(r['nflverse_game_id'],r['nflverse_play_id']):r for r in ftn_rows}
    assert len(ftn)==len(ftn_rows)
    players=player_tables()
    injuries={}
    for m in re.finditer(r'<div class="d3-o-section-sub-title"><span>(.*?)</span></div></div><div[^>]*><table.*?</table>', read('nfl-injuries'),re.S):
        injuries[clean(m[1])]=[dict(zip(('name','position','injury','practice','game_status'),r)) for r in table_rows(m[0]) if len(r)==5 and r[0]!='Player']
    assert len(injuries)==32 and 'Injuries - WEEK 4' in clean(read('nfl-injuries'))
    monday=defaultdict(list)
    lines=text_lines(read('official-tb-week5-monday'))
    start=next(i for i,s in enumerate(lines) if s.startswith('Read below for the full injury report'))
    current=None
    for line in lines[start+1:]:
        if line=='Related Content':break
        if line in ('Buccaneers','Cowboys'):
            current={'Buccaneers':'TB','Cowboys':'DAL'}[line];continue
        match=re.fullmatch(r'(?:(LB|TE|QB|CB|S|OLB|WR|RB|T|G) )?(.+?) \((.*?)\) -\s*(FP|LP|DNP) \(Mon\.\)',line)
        if current and match:
            monday[current].append(dict(position=match[1],name=match[2],injury=match[3],practice=match[4],date='2026-10-05',estimated=True))
    assert len(monday['TB'])==7 and len(monday['DAL'])==10
    records={team:[0,0,0] for team in TEAMS}; game_results={}
    for gid,gr in games.items():
        last=gr[-1]; home=BY_CODE[last['home_team']]; away=BY_CODE[last['away_team']]
        hs,aws=int(last['home_score']),int(last['away_score'])
        for team,win in ((home,hs>aws),(away,aws>hs)):
            records[team][2 if hs==aws else 0 if win else 1]+=1
        if gid.split('_')[1]=='04':game_results[gid]=dict(home=home,away=away,home_score=hs,away_score=aws)
    schedule4,schedule5,schedule6=schedule(4),schedule(5),schedule(6)
    for e in schedule4:
        same=[g for g in game_results.values() if g['home']==e['home'] and g['away']==e['away']]
        assert len(same)==1
        summary=e.get('summary')
        if isinstance(summary,dict):
            assert summary['phase']=='FINAL'
            for side in ('home','away'):
                assert summary[side+'Team']['score']['total']==same[0][side+'_score'],(e['id'],'score conflict')
    upcoming={team:e for e in schedule5 for team in (e['home'],e['away'])}
    byes=sorted(set(TEAMS)-set(upcoming)); assert byes==['Carolina Panthers','Kansas City Chiefs']
    nextgames={team:next(e for e in schedule6 if team in (e['home'],e['away'])) for team in byes}
    previous=json.loads((ROOT/'oct3-refresh-evidence.json').read_text(encoding='utf-8'))
    result={}; exceptions=[]
    for team,slug in TEAMS.items():
        code=CODES[slug]; source=ROOT.parent/f'{slug}.md'; archived=ROOT.parent/'archive/week-4'/source.name
        text=(archived if archived.exists() else source).read_text(encoding='utf-8')
        rr=[r for r in rows if r['posteam']==code]
        gids=sorted(g for g,gr in games.items() if code in (gr[0]['home_team'],gr[0]['away_team'])); assert len(gids)==4
        week4=next(g for g in gids if g.split('_')[1]=='04')
        week4rows=[r for r in rr if r['game_id']==week4]
        opponent=next(c for c in (games[week4][0]['home_team'],games[week4][0]['away_team']) if c!=code)
        modeled=[r for r in rr if r['play_type'] in ('pass','run') and r['qb_spike']!='1' and r['qb_kneel']!='1' and r['two_point_attempt']!='1' and num(r,'pass_oe') is not None]
        assert modeled and all(abs(num(r,'pass_oe')-100*(num(r,'pass')-num(r,'xpass')))<1e-6 for r in modeled)
        intervals=[]
        for gid in gids:
            for a,b in zip(games[gid],games[gid][1:]):
                if not (a['posteam']==b['posteam']==code and a['fixed_drive']==b['fixed_drive'] and a['qtr']==b['qtr']):continue
                if any(r['play_type'] not in ('pass','run') or r['two_point_attempt']=='1' or r['qb_kneel']=='1' or r['qb_spike']=='1' or r['timeout']=='1' for r in (a,b)):continue
                if any(num(r,'qtr')>3 or num(r,'half_seconds_remaining')<=120 or num(r,'score_differential') is None or abs(num(r,'score_differential'))>8 for r in (a,b)):continue
                delta=num(a,'game_seconds_remaining')-num(b,'game_seconds_remaining')
                if 0<delta<=60:intervals.append(dict(game_id=gid,play_id=a['play_id'],next_play_id=b['play_id'],seconds=delta))
        assert intervals
        statistical=[r for r in rr if r['play_type'] in ('pass','run','qb_spike') and r['two_point_attempt']!='1' and r['play_deleted']!='1']
        dropbacks=[]
        for gid in gids:
            gr=[r for r in statistical if r['game_id']==gid]
            attempts=sum(r['pass_attempt']=='1' and r['sack']!='1' for r in gr); sacks=sum(r['sack']=='1' for r in gr); scramble=sum(r['qb_scramble']=='1' for r in gr)
            dropbacks.append(dict(game_id=gid,attempts=attempts,sacks=sacks,scrambles=scramble,spikes=sum(r['qb_spike']=='1' for r in gr),dropbacks=attempts+sacks+scramble))
        fourbase=[r for r in rows if r['defteam']==code and r['play_type'] in ('pass','run') and r['two_point_attempt']!='1' and (r['pass_attempt']=='1' or r['sack']=='1' or r['qb_scramble']=='1')]
        joined=[(r,ftn[(r['game_id'],r['play_id'])]) for r in fourbase if (r['game_id'],r['play_id']) in ftn]
        usable=[(r,f) for r,f in joined if f['n_pass_rushers'] and int(f['n_pass_rushers'])>0]
        four=dict(n=sum(f['n_pass_rushers']=='4' for r,f in usable),denominator=len(usable),defensive_dropbacks=len(fourbase),joined=len(joined),
            games=sorted({r['game_id'] for r,f in usable}),excluded=len(fourbase)-len(usable),rate=100*sum(f['n_pass_rushers']=='4' for r,f in usable)/len(usable))
        weapons=[]
        for line in text.splitlines():
            if not line.startswith('| ') or line.startswith('| Player'):continue
            cells=[c.strip() for c in line.strip('|').split('|')]
            if len(cells)!=7:continue
            name=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',cells[0]); row=players.get((code,normalized_name(name)))
            short=normalized_name(name[0]+'.'+' '.join(name.split()[1:]))
            short={'Michael Wilson':'miwilson','Bijan Robinson':'birobinson','Chig Okonkwo':'cokonkwo'}.get(name,short)
            candidates={r['receiver_player_id'] for r in statistical if r['receiver_player_id'] and normalized_name(r['receiver_player_name']) in (short,normalized_name(name))}
            recplays=[r for r in statistical if len(candidates)==1 and r['receiver_player_id'] in candidates and r['complete_pass']=='1' and r['play_type']=='pass']
            receiving=dict(ids=sorted(candidates),receptions=len(recplays),yards=sum(num(r,'receiving_yards') or 0 for r in recplays),explosive=sum((num(r,'receiving_yards') or 0)>=20 for r in recplays),plays=[dict(game_id=r['game_id'],play_id=r['play_id'],yards=num(r,'receiving_yards')) for r in recplays]) if len(candidates)==1 else None
            issue=[]; target='UNVERIFIED'; yprr='UNVERIFIED'; routes=None
            if row:
                rc=row['cells']; target=rc[13] if row['position']=='RB' else rc[4]
                if row['position'] in ('WR','TE'):
                    routes=int(rc[1]); yprr=rc[11]
                    if not routes or abs(float(rc[3].replace(',',''))/routes-float(yprr))>.016:issue.append('provider routes/yardage/YPRR do not reconcile');yprr='UNVERIFIED'
                    if receiving and (int(rc[2])!=receiving['receptions'] or int(rc[3].replace(',',''))!=receiving['yards']):issue.append('Sumer and nflverse receiving totals differ');yprr='UNVERIFIED'
                    if name=='Zay Flowers':issue.append('route exposure remains independently unverified after prior anomaly');yprr='UNVERIFIED'
            else:issue.append('no matching current Sumer row')
            if receiving is None:issue.append('receiving identity unresolved')
            w=dict(name=name,position=cells[1],target_share=target,route_share='UNVERIFIED',yprr=yprr,routes=routes,sumer=row,nflverse=receiving,issues=issue)
            weapons.append(w)
            if issue:exceptions.append(dict(team=team,**w))
        depth=table_rows(read(f'official-{code.lower()}-depth'))
        if code=='HOU':
            assert 'tzlxyt90g3ccnnikdguu' in read('official-hou-depth')
            depth=previous[slug]['depth_all']
        for r in depth:
            if not r:continue
            r[0]={'LOT':'LT','ROT':'RT'}.get(r[0],r[0])
            for i in range(1,len(r)):r[i]=re.sub(r'^\d+\s+','',r[i])
        qbcounts=Counter(r['passer_player_name'] for r in week4rows if r['passer_player_name'] and r['pass_attempt']=='1')
        qbrows=[]
        for (c,n),r in players.items():
            if c==code and r['position']=='QB':qbrows.append(r)
        qbnames=sorted(qbcounts,key=qbcounts.get,reverse=True)
        currentqbs=[]
        for n in qbnames:
            matches=[r for r in qbrows if normalized_name(r['name'][0]+'.'+' '.join(r['name'].split()[1:]))==normalized_name(n)]
            currentqbs.append(dict(pbp_name=n,week4_pass_attempt_flags=qbcounts[n],sumer=matches[0] if len(matches)==1 else None))
        rbrows=sorted((r for (c,n),r in players.items() if c==code and r['position']=='RB'),key=lambda r:int(r['cells'][1]),reverse=True)
        def rates(table,higher):
            r=table[team]
            return {label:dict(value=r[i],rank=rank(table,i,team,higher)) for label,i in [('epa_play',2),('epa_pass',5),('epa_rush',6),('success',4)]}
        result[slug]=dict(team=team,code=code,games=gids,record='-'.join(map(str,records[team][:2]))+('-'+str(records[team][2]) if records[team][2] else ''),
            offense=rates(off,True),defense=rates(defense,False),personnel=personnel[team],personnel_plays=samples[team],
            week4_result=game_results[week4],week4_game_id=week4,week4=game_rates(week4rows),opponent_week4=game_rates([r for r in rows if r['posteam']==opponent and r['game_id']==week4]),
            upcoming=upcoming.get(team),bye=team in byes,next_after_bye=nextgames.get(team),
            prior={label:re.search(r'^- \*\*'+label+r':\*\* (.*)$',text,re.M)[1] for label in ('Primary Matchup Advantage','Primary Matchup Risk','Active Falsifiers')},
            proe=mean(num(r,'pass_oe') for r in modeled),proe_n=len(modeled),proe_plays=[dict(game_id=r['game_id'],play_id=r['play_id'],pass_oe=num(r,'pass_oe')) for r in modeled],
            tempo=mean(i['seconds'] for i in intervals),tempo_n=len(intervals),tempo_intervals=intervals,dropbacks_by_game=dropbacks,dropbacks=sum(d['dropbacks'] for d in dropbacks),
            four_man=four,weapons=weapons,depth=depth,injuries_week4=injuries['49ers' if code=='SF' else team.split()[-1]],week5_practice=monday.get(code,[]),
            quarterbacks=currentqbs,running_backs=rbrows[:2],sharp={k:v[team] for k,v in sharp.items()},
            prior_staff=re.search(r'^- \*\*Coaching Staff:\*\* (.*)$',text,re.M)[1])
    out_dir=Path(out_dir)
    atomic_write_text(out_dir/'week5-refresh-evidence.json',json.dumps(result,indent=2,ensure_ascii=False))
    atomic_write_text(out_dir/'week5-receiving-exceptions.json',json.dumps(exceptions,indent=2,ensure_ascii=False))
    atomic_write_text(out_dir/'week5-personnel-exceptions.json',json.dumps(personnel_issues,indent=2))
    print(json.dumps(dict(teams=len(result),games=len(games),byes=byes,weapons=sum(len(e['weapons']) for e in result.values()),receiving_exceptions=[dict(team=e['team'],name=e['name'],issues=e['issues']) for e in exceptions],personnel_exceptions=personnel_issues),indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir',type=Path,default=ROOT,help='write evidence here (default: alongside the captures)')
    main(parser.parse_args().out_dir)
