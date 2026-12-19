"""Independently reconcile active Week 5 profiles with dated source records.

audit() can check a staged set before publication (apply_week5_refresh.py) or the active
set. Every capture is verified through the manifest; a failed fetch of a capture the
build needs fails the audit, and failed context-only fetches are reported, not skipped.
"""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import csv
import hashlib
import json
import re
from build_oct3_refresh import table_rows
from build_week5_refresh import REQUIRED_CAPTURES
from capture_lib import manifest_problems, resolve_capture, sha256_file

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'sources'
DATE='2026-10-06'
SCORE_RE=r'Directional component \*\*(supported|contradicted|insufficient sample|not tested)\*\*; mechanism \*\*Inconclusive\*\*\.'

def audit(profiles_dir=ROOT,index_path=None,link_roots=()):
    profiles_dir=Path(profiles_dir);index_path=Path(index_path or ROOT.parent/'README.md')
    data=json.loads((SOURCE/'week5-refresh-evidence.json').read_text(encoding='utf-8'))
    # Profiles are lowercase team slugs; inventories such as CURRENT.md may share the folder.
    profile_md={p.stem for p in profiles_dir.glob('*.md') if re.fullmatch(r'[a-z0-9-]+',p.stem)}
    assert len(data)==32 and profile_md==set(data),sorted(profile_md^set(data))
    manifest=json.loads((SOURCE/'week5-source-manifest.json').read_text(encoding='utf-8'))
    problems,failed_optional=manifest_problems(manifest,SOURCE,REQUIRED_CAPTURES)
    assert not problems,problems
    capture=lambda key:resolve_capture(manifest,key,SOURCE)
    raw=list(csv.DictReader(capture('nflverse-pbp').open(encoding='utf-8')))
    raw=[r for r in raw if r['season']=='2026' and r['season_type']=='REG' and r['week'] in ('1','2','3','4')]
    games=defaultdict(list)
    for r in raw:games[r['game_id']].append(r)
    assert len(games)==64 and len({(r['game_id'],r['play_id']) for r in raw})==len(raw)
    archive_manifest=json.loads((ROOT/'archive/week-4/week4-archive-manifest.json').read_text(encoding='utf-8'))
    for item in archive_manifest['files']:
        assert hashlib.sha256((ROOT/'archive/week-4'/item['file']).read_bytes()).hexdigest()==item['sha256'],item['file']
    release=profiles_dir/'active-release.json'
    if release.exists():  # the active set must be exactly one published release, never a mix
        for item in json.loads(release.read_text(encoding='utf-8'))['files']:
            path=ROOT.parent/item['file']
            assert path.exists() and sha256_file(path)==item['sha256'],('active set differs from release manifest',item['file'])
    tables={}
    for side in ('offense','defense'):
        rr=table_rows(capture(f'sumer-{side}').read_text(encoding='utf-8'))
        tables[side]={re.sub(r'^\d+\s*\.\s*','',r[0]):r for r in rr if len(r)>6 and r[1]=='2026'}
        assert len(tables[side])==32
    ftnrows=list(csv.DictReader(capture('ftn-charting').open(encoding='utf-8')))
    ftn={(r['nflverse_game_id'],r['nflverse_play_id']):r for r in ftnrows}
    assert len(ftn)==len(ftnrows)
    assert len({r['nflverse_game_id'] for r in ftnrows})==63
    assert set(games)-{r['nflverse_game_id'] for r in ftnrows}=={'2026_04_ATL_NO'}
    total_weapons=total_dropbacks=total_proe=0
    for slug,e in data.items():
        text=(profiles_dir/(slug+'.md')).read_text(encoding='utf-8')
        assert text.startswith(f"## {e['team']} — Tactical & Metric Profile")
        assert f"Weeks 1–4 (Record: {e['record']})" in text
        assert 'Week 4 Game-State Note' not in text and 'Historical Week 4 fixture' not in text
        for section in range(6):assert len(re.findall(rf'^### {section}\. ',text,re.M))==1
        assert 'Weekly Matchup & Falsifier Audit (Week 4)' in text
        assert 'historical Week 4' in text and 'Sharp Weeks 1–3' in text
        assert 'These practice/game designations do not carry forward to Week 5.' in text
        if e.get('week5_practice'):
            line=next(l for l in text.splitlines() if l.startswith('- **Week 5 Estimated Practice'))
            assert 'Monday October 5' in line and 'Walkthrough estimates' in line
            assert len(e['week5_practice'])==(7 if e['code']=='TB' else 10)
            for row in e['week5_practice']:assert row['name'] in line
        if e['code'] in ('DAL','PIT'):assert 'traded from Pittsburgh to Dallas before Week 4' in text
        assert (ROOT/'archive/week-4'/(slug+'.md')).exists()
        archived=(ROOT/'archive/week-4'/(slug+'.md')).read_text(encoding='utf-8')
        assert 'Sample Window: 2026 Regular Season Weeks 1–3' in archived.replace('**','')
        code=e['code'];teamgames=[rr for rr in games.values() if code in (rr[0]['home_team'],rr[0]['away_team'])]
        assert len(teamgames)==4
        wins=losses=ties=0
        for rr in teamgames:
            last=rr[-1];home=last['home_team']==code
            own=int(last['home_score'] if home else last['away_score']);opp=int(last['away_score'] if home else last['home_score'])
            wins+=own>opp;losses+=own<opp;ties+=own==opp
        record=f'{wins}-{losses}'+(f'-{ties}' if ties else '')
        assert e['record']==record
        for side in ('offense','defense'):
            line=next(l for l in text.splitlines() if l.startswith('- **Cumulative Team Efficiency:' if side=='offense' else '- **Cumulative Defensive Allowed:'))
            for label,i in [('epa_play',2),('epa_pass',5),('epa_rush',6),('success',4)]:
                value=float(tables[side][e['team']][i].rstrip('%'))
                vals=[float(r[i].rstrip('%')) for r in tables[side].values()]
                above=sum(v>value if side=='offense' else v<value for v in vals)
                rank=f"{'T-' if vals.count(value)>1 else ''}{above+1}/32"
                assert e[side][label]['rank']==rank
                displayed=tables[side][e['team']][i] if label=='success' else f'{value:+.2f}'
                assert f'{displayed} ({rank})' in line
        rr=[r for r in raw if r['posteam']==code]
        modeled=[r for r in rr if r['play_type'] in ('pass','run') and r['qb_kneel']!='1' and r['qb_spike']!='1' and r['two_point_attempt']!='1' and r['pass_oe']]
        proe=mean(float(r['pass_oe']) for r in modeled)
        assert abs(proe-e['proe'])<1e-10 and len(modeled)==e['proe_n']
        assert f"PROE **{proe:+.2f} percentage points**" in text
        total_proe+=len(modeled)
        live=[r for r in rr if r['play_type'] in ('pass','run','qb_spike') and r['two_point_attempt']!='1' and r['play_deleted']!='1']
        db=sum(r['pass_attempt']=='1' and r['sack']!='1' for r in live)+sum(r['sack']=='1' for r in live)+sum(r['qb_scramble']=='1' for r in live)
        assert db==e['dropbacks'] and f'**{db}** (W1:' in text
        total_dropbacks+=db
        for interval in e['tempo_intervals']:
            a=next(r for r in games[interval['game_id']] if r['play_id']==interval['play_id'])
            b=next(r for r in games[interval['game_id']] if r['play_id']==interval['next_play_id'])
            assert float(a['game_seconds_remaining'])-float(b['game_seconds_remaining'])==interval['seconds']
        assert abs(mean(i['seconds'] for i in e['tempo_intervals'])-e['tempo'])<1e-10
        assert f"**{e['tempo']:.2f} s** ({len(e['tempo_intervals'])} intervals)" in text
        base=[r for r in raw if r['defteam']==code and r['play_type'] in ('pass','run') and r['two_point_attempt']!='1' and (r['pass_attempt']=='1' or r['sack']=='1' or r['qb_scramble']=='1')]
        charted=[ftn[(r['game_id'],r['play_id'])] for r in base if (r['game_id'],r['play_id']) in ftn]
        usable=[r for r in charted if r['n_pass_rushers'] and int(r['n_pass_rushers'])>0]
        four=e['four_man'];n=sum(r['n_pass_rushers']=='4' for r in usable)
        assert four['n']==n and four['denominator']==len(usable) and four['excluded']==len(base)-len(usable)
        assert f"({n}/{len(usable)} usable charted defensive dropbacks; {len(four['games'])}/4 games;" in text
        for w in e['weapons']:
            line=next(l for l in text.splitlines() if l.startswith('| '+w['name']+' |'))
            cells=[c.strip() for c in line.strip('|').split('|')]
            assert cells[2]==w['target_share'] and cells[3]=='UNVERIFIED' and cells[4]==w['yprr']
            if w['nflverse']:
                rcv=[r for r in live if r['receiver_player_id'] in w['nflverse']['ids'] and r['complete_pass']=='1' and r['play_type']=='pass']
                count=sum(float(r['receiving_yards'])>=20 for r in rcv)
                assert w['nflverse']['receptions']==len(rcv) and w['nflverse']['explosive']==count and cells[5]==str(count)
            else:assert cells[5]=='UNVERIFIED'
            total_weapons+=1
        assert re.search(r'Best Feature Hypothesis:\*\* '+SCORE_RE,text)
        assert re.search(r'Worst Feature Hypothesis:\*\* '+SCORE_RE,text)
        assert not re.search(r'\*\*(Confirmed|Falsified)\.\*\*',text),(slug,'single-sign Confirmed/Falsified label')
        assert 'Primary Matchup Advantage (screening candidate):' in text and 'pre-registered in' in text
        if e['bye']:
            assert 'Week 5 **BYE**.' in text and 'No Week 5 game or wager applies' in text
            g=e['next_after_bye']
        else:
            g=e['upcoming'];assert 'Week 5 **BYE**.' not in text
        assert g['local_date'] in text and g['local_time'] in text and g['venue']['name'] in text
        opp=g['home'] if e['team']==g['away'] else g['away']
        assert opp in text.split('- **Next Opponent:** ',1)[1].split('\n',1)[0]
        if not e['bye']:
            partner=next(x for x in data.values() if x['team']==opp)
            assert partner['upcoming']['id']==g['id']
        for label,target in re.findall(r'\[([^]]+)\]\(([^)]+)\)',text):
            if target.startswith(('http:','https:')):continue
            assert any((Path(base)/target).exists() for base in (*link_roots,ROOT)),(slug,label,target)
    index=index_path.read_text(encoding='utf-8')
    assert len(re.findall(r'\]\(2026/[^/]+\.md\)',index))==32
    assert 'Weeks 1–4' in index and 'Week 5 Readiness' in index
    return dict(status='PASS',teams=32,games=64,team_games=128,weapon_rows=total_weapons,dropbacks=total_dropbacks,proe_plays=total_proe,
        ftn_games=63,ftn_missing_game='2026_04_ATL_NO',byes=['Carolina Panthers','Kansas City Chiefs'],
        captured_sources=sum('error' not in r for r in manifest),required_captures_verified=len(REQUIRED_CAPTURES),
        failed_optional_captures=failed_optional,archived_files=len(archive_manifest['files']),
        week5_monday_practice_rows=17,
        limits=['Sharp charting remains Weeks 1–3','Default practice/game-status tables remain Week 4; Week 5 Monday TB/DAL estimates added','Remaining Week 5 practice, final actives and starter confirmation pending','Route shares UNVERIFIED','Zay Flowers route exposure; Khalil Shakir and Deebo Samuel receiving conflicts remain flagged'])

if __name__=='__main__':
    result=audit()
    (SOURCE/'week5-audit-result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
