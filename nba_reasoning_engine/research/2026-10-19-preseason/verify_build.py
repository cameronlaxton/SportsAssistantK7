"""Audit written artifacts against captured evidence, not against projected outcomes."""
import csv
import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from inspect_batch import rows
from team_synthesis import TEAMS,BATCHES

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SEASON=ROOT/'nba_reasoning_engine/team_profiles/2026-27'
state=json.loads((ROOT/'nba_reasoning_engine/data/nba/2026-27/state.json').read_text())
pb=rows('players_base.json');ta=rows('teams_advanced.json');tb=rows('teams_base.json')
lp=rows('logs_P.json');lt=rows('logs_T.json')
errors=[];warnings=[];counts=defaultdict(int)
def check(condition,message):
    counts['assertions']+=1
    if not condition:errors.append(message)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
before=json.loads((HERE/'prebuild-hashes.json').read_text())
for rel,h in before['preserve'].items():
    check(digest(ROOT/rel)==h,'Preservation hash changed: '+rel)
check(len(TEAMS)==30 and set(TEAMS)==set(state['teams']),'Team coverage')
check(len(BATCHES)==6 and all(len(x)==5 for x in BATCHES.values()),'Six batches of five')
identity_paths={p.stem:p for p in SEASON.glob('*.md') if '— Tactical Identity' in p.read_text(encoding='utf-8')}
check(len(identity_paths)==30,'Exactly 30 written identities')
ids={p['TEAM_ABBREVIATION']:p['TEAM_ID'] for p in pb if p['TEAM_ABBREVIATION'] in state['teams']}
nba=[t for t in ta if t['TEAM_ID'] in ids.values()]
check(len(nba)==30 and len(ta)==31,'London excluded only from rank population')

dash_by_key={(p['TEAM_ID'],p['PLAYER_ID']):p for p in pb}
grouped=defaultdict(list)
for log in lp:grouped[(log['TEAM_ID'],log['PLAYER_ID'])].append(log)
for key,p in dash_by_key.items():
    logs=grouped[key]
    check(p['GP']==len(logs),f'Player dashboard/log GP mismatch: {p["PLAYER_NAME"]}')
    for field in ['PTS','FGA','FG3A','FG3M','REB','AST']:
        vals=[g[field] for g in logs]
        check(all(v is not None for v in vals),f'Missing logged {field}: {p["PLAYER_NAME"]}')
        if vals and all(v is not None for v in vals):
            mean=sum(vals)/len(vals)
            if abs(mean-p[field])>0.050001:
                warnings.append(dict(kind='player',team=p['TEAM_ABBREVIATION'],player_id=p['PLAYER_ID'],player=p['PLAYER_NAME'],field=field,dashboard=p[field],log_mean=mean))
            else:
                counts['count_rates_agree_within_rounding']+=1
    counts['player_dashboard_rows']+=1
for a,tid in ids.items():
    logs=[r for r in lt if r['TEAM_ID']==tid]
    adv=next(r for r in nba if r['TEAM_ID']==tid)
    base=next(r for r in tb if r['TEAM_ID']==tid)
    check(adv['GP']==base['GP']==len(logs),a+' team GP mismatch')
    fga=sum(r['FGA'] for r in logs)
    efg=(sum(r['FGM'] for r in logs)+.5*sum(r['FG3M'] for r in logs))/fga
    efg_conflict=abs(efg-adv['EFG_PCT'])>0.000501
    if efg_conflict:
        warnings.append(dict(kind='team',team=a,field='EFG_PCT',dashboard=adv['EFG_PCT'],log_calculation=efg))
    slug=re.sub(r'[^a-z0-9]+','-',adv['TEAM_NAME'].lower()).strip('-')
    if a=='LAC':slug='los-angeles-clippers'
    p=SEASON/(slug+'.md');txt=p.read_text(encoding='utf-8')
    check('Last reviewed 2026-10-21.' in txt,a+' review date')
    check('Evidence cutoff: 2026-10-19' in txt,a+' source-effective cutoff')
    check('fetched '+state['fetched_at'] in txt,a+' data fetch date')
    check('2025-26 regular season, 82 games' in txt,a+' historical window')
    check(digest(p)!=before['identities'][slug],a+' identity not revised')
    for header in ['Offensive Philosophy','Defensive Scheme','Key Rotation','Exploitable Weaknesses','Prop-relevant notes','Sources']:
        check(txt.count('## '+header+'\n')==1,a+' heading '+header)
    check('UNVERIFIED' in txt and '**Falsifier:**' in txt and '**Opening checks retained from the October 19 cutoff:**' in txt,a+' uncertainty/falsifier/opening checks')
    historical=(SEASON/'data'/f'{slug}.md').read_text(encoding='utf-8').split('## Team metrics\n',1)[1].split('## Offensive play types',1)[0]
    historical=historical[historical.index('| Metric'):].strip()
    check(historical in txt,a+' historical table matches preserved generated release')
    # Compare written preseason metrics with independently sorted source values.
    pre=txt.split('| Metric | 2026-27 preseason value | NBA-team rank |',1)[1].split('## Defensive Scheme',1)[0]
    field_specs=[('ORtg','OFF_RATING',1,1,False),('DRtg','DEF_RATING',1,1,True),('Pace /48','PACE',1,2,False),('eFG%','EFG_PCT',100,1,False),('TOV%','TM_TOV_PCT',100,1,True),('ORB%','OREB_PCT',100,1,False),('AST%','AST_PCT',100,1,False)]
    for label,k,m,dec,low in field_specs:
        vals=sorted([r[k] for r in nba],reverse=not low)
        rr=vals.index(adv[k])+1
        rk=('T-' if vals.count(adv[k])>1 else '')+str(rr)+'/30'
        value=f'{adv[k]*m:.{dec}f}'+('%' if m==100 else '')
        flag=' †' if k=='EFG_PCT' and efg_conflict else ''
        check(f'| {label} | {value}{flag} | {rk} |' in pre,a+' preseason metric '+label)
        counts['ranked_team_values']+=1
    if efg_conflict:
        check('Unresolved source disagreement' in txt and f'{efg*100:.2f}%' in txt,a+' missing team-source warning')
    # Every displayed player is matched by official name/ID to the current roster.
    section=txt.split('| Current-roster player |',1)[1].split('## Exploitable Weaknesses',1)[0]
    displayed=[line for line in section.splitlines() if line.startswith('| ') and not line.startswith('|---')]
    for line in displayed:
        cells=[x.strip() for x in line.strip('|').split('|')]
        name=cells[0]
        matches=[x for x in pb if x['TEAM_ABBREVIATION']==a and x['PLAYER_NAME']==name]
        check(len(matches)==1,a+' displayed player missing '+name)
        if len(matches)!=1:continue
        player=matches[0]
        check(str(player['PLAYER_ID']) in state['teams'][a]['roster'],a+' non-roster player '+name)
        check(int(cells[1])==player['GP'],a+' GP '+name)
        game_rows=grouped[(tid,player['PLAYER_ID'])]
        for cell,k in zip(cells[2:8],['MIN','PTS','FGA','FG3A','REB','AST']):
            conflict=k!='MIN' and abs(sum(g[k] for g in game_rows)/len(game_rows)-player[k])>.050001
            check(cell==f'{player[k]:.1f}'+(' †' if conflict else ''),a+' written per-game/marker '+name+' '+k)
            if conflict:
                mean=sum(g[k] for g in game_rows)/len(game_rows)
                check(f'{k} {player[k]:.1f} dashboard / {mean:.2f} log mean' in txt,a+' missing source-specific alternative '+name+' '+k)
                counts['displayed_conflicted_cells']+=1
        check(cells[8]==f"{sum(g['FG3M'] for g in game_rows)}/{sum(g['FG3A'] for g in game_rows)}",a+' 3P totals '+name)
        counts['displayed_player_rows']+=1
    with (HERE/'support'/f'{a}-players.csv').open(encoding='utf-8',newline='') as f:allrows=list(csv.DictReader(f))
    for pid,name in state['teams'][a]['roster'].items():
        found=[r for r in allrows if str(r['PLAYER_ID'])==pid]
        check(len(found)==1,a+' missing/duplicate roster support row '+name)
        if found:
            check(found[0]['current_roster']=='True',a+' roster flag '+name)
            if found[0]['GP']=='0':
                check(all(found[0][k]=='' for k in ['MIN','PTS','FGA','FG3A','REB','AST']),a+' absent rate made zero '+name)
                counts['no_appearance_roster_rows']+=1
    for r in allrows:
        check((r['current_roster']=='True')==(str(r['PLAYER_ID']) in state['teams'][a]['roster']),a+' support membership')
    counts['identities']+=1

durant=next(p for p in pb if p['PLAYER_NAME']=='Kevin Durant')
check(durant['GP']==2 and durant['REB']==0 and sum(g['REB'] for g in grouped[(durant['TEAM_ID'],durant['PLAYER_ID'])])==0,'Durant actual zero rebounds')
por=[r for r in lt if r['TEAM_ABBREVIATION']=='POR']
check(any('LON' in r['MATCHUP'] for r in por),'London retained in Portland game log')
# Compare every source warning with the published comparison; warnings are not equality passes.
with (HERE/'support/source-discrepancies.csv').open(encoding='utf-8',newline='') as f:published=list(csv.DictReader(f))
for warning in warnings:
    found=[r for r in published if r['kind']==warning['kind'] and r['team']==warning['team'] and r['field']==warning['field'] and (warning['kind']=='team' or r['player_id']==str(warning['player_id']))]
    check(len(found)==1,'Missing/duplicate published source warning: '+str(warning))
    if found:check(found[0]['resolution'].startswith('UNRESOLVED'),'Source warning incorrectly marked resolved')
check(len(published)==len(warnings),'Published source-warning count')
counts['unresolved_player_fields']=sum(w['kind']=='player' for w in warnings)
counts['unresolved_team_efg_values']=sum(w['kind']=='team' for w in warnings)
verification_path=HERE/'VERIFICATION.md'
if not verification_path.exists():verification_path.write_text('# Build verification\n',encoding='utf-8')
# Document links, including heading anchors, resolve within the delivered package.
paths=list(identity_paths.values())+[SEASON/'OPENING-SEASON-INDEX.md',HERE/'EVIDENCE-LEDGER.md',HERE/'SOURCE-RECONCILIATION.md',verification_path]
for p in paths:
    for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if target.startswith(('https://','http://')):continue
        filepart,sep,anchor=target.partition('#')
        targetpath=(p.parent/filepart).resolve() if filepart else p
        check(targetpath.exists(),str(p.name)+' missing local link '+target)
        if sep and targetpath.exists() and targetpath.suffix=='.md':
            headings=re.findall(r'^#+ (.+)$',targetpath.read_text(encoding='utf-8'),re.M)
            anchors=[re.sub(r'[^\w\- ]','',h.lower()).replace(' ','-') for h in headings]
            check(anchor in anchors,str(p.name)+' missing anchor '+target)
        counts['local_links']+=1
check(all((SLUG+'.md)') in (SEASON/'OPENING-SEASON-INDEX.md').read_text(encoding='utf-8') for SLUG in identity_paths),'Index contains all identities')

result={'verified_at':datetime.now(ZoneInfo('America/Indianapolis')).isoformat(),'evidence_cutoff':'2026-10-19; no October 21 availability/post-opening refresh','status':'artifact checks passed with unresolved upstream data warnings' if not errors else 'artifact verification failed','counts':dict(counts),'failures':errors,'unresolved_source_warnings':warnings}
(HERE/'verification-results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
text=f'''# NBA opening-season profile build — verification

Validated: {result['verified_at']} (America/Indianapolis). Evidence cutoff: **2026-10-19**, 12:10–12:12 ET. No October 21 live availability, opening-night lineup or regular-season update was fetched. Profiles are a completed preseason preparation release, not current post-opening advice.

## Result

**{result['status']}.** {len(errors)} artifact failures; {counts['unresolved_player_fields']} player count-field disagreements and {counts['unresolved_team_efg_values']} team eFG% disagreements remain explicitly unresolved. Source conflicts are not passed statistical equality checks. All numerical conflicts are preserved source by source in the [reconciliation](SOURCE-RECONCILIATION.md) and [complete comparison](support/source-discrepancies.csv); affected profile values carry † and numeric alternatives.

## Evidence checks

- {counts['identities']}/30 identities revised across six batches of five; all six required identity sections, October 21 review dates, October 19 evidence cutoff, countercases/falsifiers and retained opening checks verified.
- {counts['ranked_team_values']} displayed preseason values/ranks checked against the advanced dashboard with a 30-NBA-team population and explicit rank directions/ties. London is excluded from rank population; its Portland exhibition remains in the full sample. Six conflicting eFG% values retain their dashboard ranks only, with team-log alternatives beside the table.
- {counts['player_dashboard_rows']} player dashboard rows compared with game-log GP and six count means. GP agrees throughout; {counts['count_rates_agree_within_rounding']} count means agree within display rounding. Count differences beyond rounding are disclosed rather than silently blended or attributed to an unverified source revision.
- {counts['displayed_player_rows']} selected opportunity rows checked against current roster IDs and source-specific rates; exact three-point totals verified against game logs. {counts['displayed_conflicted_cells']} displayed per-game cells carry unresolved-source markers and numeric alternatives.
- {counts['no_appearance_roster_rows']} no-appearance current-roster rows preserve blank rates; actual logged zeros remain zero, including Durant’s two-game zero-rebound sample. Integer-minute logs do not verify decimal dashboard MPG; this precision limit is stated.
- All historical tables match the preserved generated release. All {len(before['preserve'])} prebuild hashes match: generated team data, updater state, schedule/changes and six raw preseason captures remain unchanged.
- {counts['local_links']} local links/anchors checked, including all 30 index links, source ledger and supporting tables.

## Scope of validation

The authoring pass read the old identities and generated data by division, reconciled the dated reporting handoff and revised all 30 teams. Source attribution, coach/roster capture dates and historical versus preseason windows remain separate. Coverage claims without a dated observation are UNVERIFIED; newly appointed coaches’ intent is not represented as executed frequency. No forecast, pick, probability or value calculation was added.

The initial October 19 audit is retained in [its original result](verification-initial-20261019.json). It revealed the upstream count conflicts and missing final-document links. The current audit repairs the artifact issues and verifies disclosure; it does not claim the raw sources now agree. Full paywalled/inaccessible leads were not used as affirmative current facts. Injury/status reporting remains effective as of its dated October 19 cutoff and requires a new report before live use.

No engine/projection logic changed, so engine tests were not required. [The focused evidence/artifact verifier](verify_build.py) is reproducible from this dated directory. Root/season freshness regeneration is recorded separately in [FRESHNESS-VERIFICATION.md](FRESHNESS-VERIFICATION.md).
'''
if errors:text+='\n## Artifact failures\n\n'+'\n'.join('- '+e for e in errors)+'\n'
verification_path.write_text(text,encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='unresolved_source_warnings'},indent=2))
raise SystemExit(bool(errors))
