"""Check saved evidence and every active October 3 profile before matchup use."""
import collections
import csv
import hashlib
import json
import re
from pathlib import Path
from statistics import mean
from audit_week3_profiles import audit

ROOT=Path(__file__).resolve().parent

def main():
    assert not audit(),audit()
    data=json.loads((ROOT/'oct3-refresh-evidence.json').read_text(encoding='utf-8'))
    raw=list(csv.DictReader((ROOT/'nflverse-pbp-2026-10-03.csv').open(encoding='utf-8')))
    pbp=[r for r in raw if r['season_type']=='REG' and r['season']=='2026' and r['week'] in ('1','2','3')]
    assert len({r['game_id'] for r in pbp})==48
    assert len({(r['game_id'],r['play_id']) for r in pbp})==len(pbp)
    lookup={(r['game_id'],r['play_id']):r for r in pbp}
    ftn={(r['nflverse_game_id'],r['nflverse_play_id']):r for r in csv.DictReader((ROOT/'ftn_charting_2026.csv').open())}
    all_rec=collections.Counter()
    for r in pbp:
        if r['play_type']=='pass' and r['complete_pass']=='1' and r['two_point_attempt']!='1' and r['play_deleted']!='1' and float(r['receiving_yards'] or 0)>=20:
            all_rec[(r['posteam'],r['receiver_player_id'])]+=1
    checked=0
    for slug,e in data.items():
        text=(ROOT.parent/(slug+'.md')).read_text(encoding='utf-8')
        assert 'Reverified 2026-10-03' in text
        assert f"{e['proe']:+.2f} percentage points" in text
        assert f"{e['neutral_game_clock_seconds']:.2f} s" in text
        assert f"{e['ftn_four_man']['rate']:.2f}%" in text
        assert f"**Team Dropback Denominator:** **{e['dropbacks']}**" in text
        assert 'current staff revalidation UNVERIFIED' not in text
        assert 'Sunday final designations pending' not in text
        assert 'all Week 4 injury statuses are as of Oct 1' not in text
        assert 'Route share, 20+ reception counts, PROE' not in text
        for pos in ('LT','LG','C','RG','RT','QB'):
            row=next(r for r in e['depth_rows'] if r[0]==pos)
            assert row[1] or (e['code']=='NE' and pos=='RG' and 'RG UNVERIFIED (first slot blank; Walter Rouse listed second)' in text)
        table=[line for line in text.splitlines() if line.startswith('| ') and not line.startswith('| Player')]
        assert len(table)==len(e['weapons'])
        assert len({w['name'] for w in e['weapons']})==len(e['weapons'])
        for w,line in zip(e['weapons'],table):
            cells=[c.strip().replace('**','') for c in line.strip('|').split('|')]
            assert cells[0]==w['name']
            assert cells[3]=='UNVERIFIED'
            actual=sum(all_rec[(e['code'],pid)] for pid in w['nflverse']['ids'])
            assert actual==w['pfr']['explosive']==w['verified_explosive']==int(cells[5])
            checked+=1
        for report_row in e['injuries']:
            # Every game designation, including those that differ from practice, must be preserved.
            if report_row['game_status']:
                assert f"{report_row['name']}: {report_row['game_status'].upper()}" in text
        for game in e['dropbacks_by_game']:
            r=[r for r in pbp if r['game_id']==game['game_id'] and r['posteam']==e['code'] and r['play_type'] in ('pass','run','qb_spike') and r['two_point_attempt']!='1' and r['play_deleted']!='1']
            attempt_ids={x['play_id'] for x in r if x['pass_attempt']=='1' and x['sack']!='1'}
            sack_ids={x['play_id'] for x in r if x['sack']=='1'}
            scramble_ids={x['play_id'] for x in r if x['qb_scramble']=='1'}
            assert not (attempt_ids&sack_ids or attempt_ids&scramble_ids or sack_ids&scramble_ids)
            assert len(attempt_ids|sack_ids|scramble_ids)==game['dropbacks']
        proe=[lookup[(r['game_id'],r['play_id'])] for r in e['proe_plays']]
        assert abs(100*mean(float(r['pass'])-float(r['xpass']) for r in proe)-e['proe'])<1e-8
        for pair in e['pace_intervals']:
            a=lookup[(pair['game_id'],pair['play_id'])];b=lookup[(pair['game_id'],pair['next_play_id'])]
            assert float(a['game_seconds_remaining'])-float(b['game_seconds_remaining'])==pair['seconds']
            assert a['posteam']==b['posteam']==e['code'] and a['fixed_drive']==b['fixed_drive']
            assert a['qtr']==b['qtr'] and int(a['qtr'])<=3
            assert all(abs(float(r['score_differential']))<=8 and float(r['half_seconds_remaining'])>120 for r in (a,b))
        four=e['ftn_four_man']
        assert sum(ftn[(r['game_id'],r['play_id'])]['n_pass_rushers']=='4' for r in four['plays'])==four['n']
        assert len(four['plays'])==four['denominator']
    assert checked==118
    assert sum(e['dropbacks'] for e in data.values())==3522
    assert sum(g['raw_pass_rows'] for e in data.values() for g in e['dropbacks_by_game'])==3751
    assert sum(g['spikes'] for e in data.values() for g in e['dropbacks_by_game'])==14
    assert sum(e['ftn_four_man']['denominator'] for e in data.values())==3498
    assert sum(e['proe_n'] for e in data.values())==5814
    for slug in ('pittsburgh-steelers','cleveland-browns'):
        assert 'already completed Oct 1' in (ROOT.parent/(slug+'.md')).read_text(encoding='utf-8')
    assert '| Darren Waller |' not in (ROOT.parent/'miami-dolphins.md').read_text(encoding='utf-8')
    for slug,name in [('baltimore-ravens','Zay Flowers'),('san-francisco-49ers','Deebo Samuel')]:
        text=(ROOT.parent/(slug+'.md')).read_text(encoding='utf-8')
        row=next(l for l in text.splitlines() if l.startswith('| '+name+' |'))
        assert row.split('|')[5].strip()=='UNVERIFIED'
    result=dict(status='PASS',teams=32,games=48,team_games=96,weapon_rows=checked,dropbacks=3522,
                raw_pass_flags=3751,proe_plays=5814,ftn_charted_dropbacks=3498,
                route_share='UNVERIFIED: compatible current numerator unavailable',
                notes=['Khalil Shakir receiving yardage conflict remains; explosive count agrees.',
                       'Darren Waller incompatible row removed; original preserved.',
                       'Zay Flowers and Deebo Samuel route/YPRR exposure quarantined.'])
    (ROOT/'oct3-audit-result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
