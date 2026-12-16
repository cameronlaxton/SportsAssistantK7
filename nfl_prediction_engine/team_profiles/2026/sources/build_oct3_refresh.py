"""Reproducible Week 4 enrichment; raw providers stay separate and traceable."""
from __future__ import annotations
from capture_lib import page_for, load_json
import collections
import csv
import hashlib
import html
import json
import re
from pathlib import Path
from statistics import mean
from build_pfr_week1_2 import TEAM_CODES, normalized_name

ROOT = Path(__file__).resolve().parent
CODE_MAP = dict(GNB='GB', KAN='KC', LVR='LV', NWE='NE', NOR='NO', SFO='SF', TAM='TB', LAR='LA')
CODES = {slug: CODE_MAP.get(code, code) for slug, code in TEAM_CODES.items()}

def clean(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', text)).split())

def text_lines(text):
    text = re.sub(r'<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>', '', text, flags=re.S)
    return [s.strip() for s in html.unescape(re.sub('<[^>]+>', '\n', text)).splitlines() if s.strip()]

def table_rows(text):
    return [[clean(c) for c in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>', row, re.S)]
            for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>', text, re.S)]

def num(row, key):
    return float(row[key]) if row.get(key) not in ('', None) else None

def main():
    raw = list(csv.DictReader((ROOT/'nflverse-pbp-2026-10-03.csv').open(encoding='utf-8')))
    rows = [r for r in raw if r['season']=='2026' and r['season_type']=='REG' and r['week'] in ('1','2','3')]
    games = collections.defaultdict(list)
    for r in rows: games[r['game_id']].append(r)
    assert len(games)==48
    assert len({(r['game_id'],r['play_id']) for r in rows})==len(rows)
    team_games=collections.defaultdict(set)
    for game, rr in games.items():
        for code in (rr[0]['home_team'],rr[0]['away_team']):team_games[code].add(game)
    assert len(team_games)==32 and all(len(g)==3 for g in team_games.values())
    ftn_rows=list(csv.DictReader((ROOT/'ftn_charting_2026.csv').open(encoding='utf-8')))
    ftn={(r['nflverse_game_id'],r['nflverse_play_id']):r for r in ftn_rows}
    assert len(ftn)==len(ftn_rows)

    injuries={}
    pages = {r['file']: r for source in ('official-pages-2026-10-03.json', 'oct3-supplemental-source-manifest.json')
             for r in load_json(ROOT / source) if 'file' in r and 'error' not in r}
    injury = 'nfl-injuries-week4-2026-10-03.html'
    content = page_for(ROOT, dict(load_json(ROOT / (injury + '.metadata.json')), file=injury)).read_text()
    for m in re.finditer(r'<div class="d3-o-section-sub-title"><span>(.*?)</span></div></div><div[^>]*><table.*?</table>', content, re.S):
        injuries[clean(m[1])]=[dict(zip(('name','position','injury','practice','game_status'),r)) for r in table_rows(m[0]) if len(r)==5 and r[0]!='Player']
    assert len(injuries)==32

    pfr={}
    for r in csv.DictReader((ROOT/'pfr-week1-2-player-map.tsv').open(encoding='utf-8-sig'),delimiter='\t'):
        key=(CODE_MAP.get(r['team'],r['team']),normalized_name(r['player']))
        pfr[key]=dict(name=r['player'],rec=int(r['box_rec']),yards=int(r['box_yards']),explosive=int(r['receptions_20plus']),weeks=[1,2])
    for line in (ROOT/'pfr-week3-receiving-catches-2026-10-02.psv').read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('#'):continue
        ix,pid,name,team,rec,yards,long,plays=line.split('|')
        key=(CODE_MAP.get(team,team),normalized_name(name))
        entry=pfr.setdefault(key,dict(name=name,rec=0,yards=0,explosive=0,weeks=[]))
        entry['rec']+=int(rec);entry['yards']+=int(yards)
        entry['explosive']+=sum(int(x.split(':')[1])>=20 for x in plays.split(',') if x)
        entry['weeks'].append(3)
    pbp=collections.defaultdict(lambda:dict(rec=0,yards=0,explosive=0,ids=set(),plays=[]))
    for r in rows:
        if r['complete_pass']!='1' or r['play_type']!='pass' or r['two_point_attempt']=='1' or r['play_deleted']=='1':continue
        key=(r['posteam'],normalized_name(r['receiver_player_name']))
        e=pbp[key];e['rec']+=1;e['yards']+=num(r,'receiving_yards') or 0
        e['explosive']+=int((num(r,'receiving_yards') or 0)>=20)
        e['ids'].add(r['receiver_player_id'])
        e['plays'].append(dict(game_id=r['game_id'],play_id=r['play_id'],yards=num(r,'receiving_yards')))

    result={};conflicts=[]
    for slug, code in CODES.items():
        baseline=ROOT.parent/'archive/week-4/pre-oct3-refresh'/f'{slug}.md'
        text=(baseline if baseline.exists() else ROOT.parent/f'{slug}.md').read_text(encoding='utf-8')
        team=re.search(r'^## (.*?) —',text)[1]
        nick='49ers' if code=='SF' else team.split()[-1]
        rr=[r for r in rows if r['posteam']==code]
        modeled=[r for r in rr if r['play_type'] in ('pass','run') and r['qb_spike']!='1' and r['qb_kneel']!='1' and r['two_point_attempt']!='1' and num(r,'pass_oe') is not None]
        assert modeled
        for r in modeled:assert abs(num(r,'pass_oe')-100*(num(r,'pass')-num(r,'xpass')))<1e-6
        intervals=[]
        for game in sorted(team_games[code]):
            gr=games[game]
            for a,b in zip(gr,gr[1:]):
                if not (a['posteam']==b['posteam']==code and a['fixed_drive']==b['fixed_drive'] and a['qtr']==b['qtr']):continue
                if any(r['play_type'] not in ('pass','run') or r['two_point_attempt']=='1' or r['qb_kneel']=='1' or r['qb_spike']=='1' or r['timeout']=='1' for r in (a,b)):continue
                if any(num(r,'qtr')>3 or num(r,'half_seconds_remaining')<=120 or num(r,'score_differential') is None or abs(num(r,'score_differential'))>8 for r in (a,b)):continue
                delta=num(a,'game_seconds_remaining')-num(b,'game_seconds_remaining')
                if 0<delta<=60:intervals.append(dict(game_id=game,play_id=a['play_id'],next_play_id=b['play_id'],seconds=delta))
        assert intervals
        entry=dict(team=team,code=code,games=sorted(team_games[code]),injuries=injuries[nick],
                   proe=mean(num(r,'pass_oe') for r in modeled),proe_n=len(modeled),
                   actual_dropback_pct=100*mean(num(r,'pass') for r in modeled),
                   expected_dropback_pct=100*mean(num(r,'xpass') for r in modeled),
                   neutral_game_clock_seconds=mean(r['seconds'] for r in intervals),pace_n=len(intervals),pace_intervals=intervals,
                   proe_plays=[dict(game_id=r['game_id'],play_id=r['play_id'],pass_oe=num(r,'pass_oe')) for r in modeled],weapons=[])
        for line in text.splitlines():
            if not line.startswith('| ') or line.startswith('| Player'):continue
            cells=[c.strip() for c in line.strip('|').split('|')]
            if len(cells)!=7:continue
            name=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',cells[0])
            previous_name=name
            if code=='MIA' and name=='Darren Waller':
                entry['quarantined_weapon']=dict(name=name,reason='No Weeks 1–3 PFR or nflverse receiving match; absent from current official depth chart. Published Sumer row cannot be reconciled to this team/sample.')
                continue
            name={'J. Price':'Jadarian Price','Chigoziem Okonkwo':'Chig Okonkwo'}.get(name,name)
            norm=normalized_name(name)
            p=pfr.get((code,norm))
            # Match full PFR name to initial.last nflverse name; require unique identity.
            short=normalized_name(name[0]+'.'+ ' '.join(name.split()[1:]))
            short={'Michael Wilson':'miwilson','Bijan Robinson':'birobinson','Chig Okonkwo':'cokonkwo'}.get(name,short)
            candidates=[(k,v) for k,v in pbp.items() if k[0]==code and k[1] in (norm,short)]
            matched=candidates[0][1] if len(candidates)==1 else None
            weapon=dict(name=name,previous_name=previous_name,pfr=p,nflverse=({**matched,'ids':sorted(matched['ids'])} if matched else None))
            if p and matched:
                weapon['verified_explosive']=p['explosive'] if p['explosive']==matched['explosive'] else None
                weapon['box_match']=p['rec']==matched['rec'] and p['yards']==matched['yards']
                if weapon['verified_explosive'] is None or not weapon['box_match']:conflicts.append(dict(team=team,**weapon))
            else:
                weapon['verified_explosive']=None
                conflicts.append(dict(team=team,**weapon))
            entry['weapons'].append(weapon)
        depth_file=ROOT/f'official-{code.lower()}-depth-2026-10-03.html'
        all_depth=table_rows(page_for(ROOT, pages[depth_file.name]).read_text())
        if code=='HOU':
            # Manually transcribed after viewing the official chart image dated Sep 29.
            all_depth=[['LT','Aireontae Ersery','Nate Thomas'],['LG','Keylan Rutledge','Wyatt Teller'],
                       ['C','Evan Brown','Jake Andrews'],['RG','Ed Ingram','Febechi Nwaiwu'],
                       ['RT','Trent Brown','Blake Fisher'],['QB','C.J. Stroud','Davis Mills'],
                       ['WR','Nico Collins','Jared Wayne'],['WR','Kayshon Boutte','Jaylin Noel'],
                       ['WR','Xavier Hutchinson'],['TE','Dalton Schultz','Foster Moreau','Marlin Klein','Cade Stover','Brevin Jordan'],
                       ['RB','David Montgomery','Woody Marks','British Brooks','Dare Ogunbowale']]
        for row in all_depth:
            if row:row[0]={'LOT':'LT','ROT':'RT'}.get(row[0],row[0])
            for i in range(1,len(row)):row[i]=re.sub(r'^\d+\s+','',row[i])
        entry['depth_rows']=[r for r in all_depth if r and r[0] in ('LT','LG','C','RG','RT','QB')]
        entry['depth_all']=all_depth
        entry['dropbacks_by_game']=[]
        for game in sorted(team_games[code]):
            gr=[r for r in rr if r['game_id']==game]
            live=[r for r in gr if r['play_type'] in ('pass','run','qb_spike') and r['two_point_attempt']!='1' and r['play_deleted']!='1']
            attempts=sum(r['pass_attempt']=='1' and r['sack']!='1' for r in live)
            sacks=sum(r['sack']=='1' for r in live);scrambles=sum(r['qb_scramble']=='1' for r in live)
            entry['dropbacks_by_game'].append(dict(game_id=game,raw_pass_rows=sum(r['pass']=='1' for r in gr),
                attempts=attempts,sacks=sacks,scrambles=scrambles,dropbacks=attempts+sacks+scrambles,
                spikes=sum(r['qb_spike']=='1' for r in live)))
        entry['dropbacks']=sum(r['dropbacks'] for r in entry['dropbacks_by_game'])
        defense_db=[r for r in rows if r['defteam']==code and r['play_type'] in ('pass','run') and r['two_point_attempt']!='1'
                    and (r['pass_attempt']=='1' or r['sack']=='1' or r['qb_scramble']=='1')]
        charted=[(r,ftn[(r['game_id'],r['play_id'])]) for r in defense_db if (r['game_id'],r['play_id']) in ftn]
        usable=[(r,f) for r,f in charted if f['n_pass_rushers'] and int(f['n_pass_rushers'])>0]
        entry['ftn_four_man']=dict(n=sum(f['n_pass_rushers']=='4' for r,f in usable),denominator=len(usable),
            defensive_dropbacks=len(defense_db),joined=len(charted),excluded_zero_or_missing=len(charted)-len(usable),
            rate=100*sum(f['n_pass_rushers']=='4' for r,f in usable)/len(usable),
            plays=[dict(game_id=r['game_id'],play_id=r['play_id'],n_pass_rushers=int(f['n_pass_rushers'])) for r,f in usable])
        coach_file=ROOT/f'official-{code.lower()}-coaches-2026-10-03.html'
        if coach_file.name in pages:
            lines=text_lines(page_for(ROOT, pages[coach_file.name]).read_text())
            entry['coach_context']=[lines[max(0,i-1):i+3] for i,line in enumerate(lines) if line.lower() in ('head coach','offensive coordinator','defensive coordinator')]
        result[slug]=entry
    (ROOT/'oct3-refresh-evidence.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    (ROOT/'oct3-receiving-conflicts.json').write_text(json.dumps(conflicts,indent=2,ensure_ascii=False),encoding='utf-8')
    print(f'{len(result)} teams; {sum(len(e["weapons"]) for e in result.values())} weapon rows; {len(conflicts)} receiving exceptions')
    for c in conflicts:print(c['team'],c['name'],'PFR',c['pfr'],'nflverse', {k:v for k,v in (c['nflverse'] or {}).items() if k!='plays'})

if __name__=='__main__':main()
