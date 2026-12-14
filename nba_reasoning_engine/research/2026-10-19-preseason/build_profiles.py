"""Render authored synthesis plus reproducible local preseason evidence. No network."""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from inspect_batch import rows
from team_synthesis import TEAMS, BATCHES, SOURCES

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1]
SEASON = ENGINE / 'team_profiles/2026-27'
STATE_PATH = ENGINE / 'data/nba/2026-27/state.json'
STATE = json.loads(STATE_PATH.read_text(encoding='utf-8'))
PB, PA, TB, TA, LP, LT = [rows(f) for f in ['players_base.json','players_advanced.json','teams_base.json','teams_advanced.json','logs_P.json','logs_T.json']]
FETCH = STATE['fetched_at']
REVIEW = '2026-10-21'
TEAM_IDS = {p['TEAM_ABBREVIATION']:p['TEAM_ID'] for p in PB if p['TEAM_ABBREVIATION'] in STATE['teams']}
NBA = [t for t in TA if t['TEAM_ID'] in TEAM_IDS.values()]
SLUG = {a:re.sub(r'[^a-z0-9]+','-',next(t['TEAM_NAME'] for t in NBA if t['TEAM_ID']==i).lower()).strip('-') for a,i in TEAM_IDS.items()}
SLUG['LAC']='los-angeles-clippers'

# Preserve source conflicts rather than silently choosing or blending endpoints.
PLAYER_CONFLICTS = {}
TEAM_CONFLICTS = {}
for player in PB:
    games=[g for g in LP if g['PLAYER_ID']==player['PLAYER_ID'] and g['TEAM_ID']==player['TEAM_ID']]
    differences={}
    for field in ['PTS','FGA','FG3A','FG3M','REB','AST']:
        values=[g[field] for g in games]
        if values and all(v is not None for v in values):
            mean=sum(values)/len(values)
            if abs(mean-player[field])>.050001:
                differences[field]=dict(dashboard=player[field],log_mean=mean)
    if differences:PLAYER_CONFLICTS[(player['TEAM_ID'],player['PLAYER_ID'])]=differences
for team in NBA:
    games=[g for g in LT if g['TEAM_ID']==team['TEAM_ID']]
    if games:
        efg=(sum(g['FGM'] for g in games)+.5*sum(g['FG3M'] for g in games))/sum(g['FGA'] for g in games)
        if abs(efg-team['EFG_PCT'])>.000501:
            TEAM_CONFLICTS[team['TEAM_ID']]=dict(dashboard=team['EFG_PCT'],log_calculation=efg)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def fmt(x, digits=1):
    return 'missing' if x is None else f'{x:.{digits}f}'

def rank(key, value, low=False):
    if value is None:
        return 'missing'
    vals = [r[key] for r in NBA if r[key] is not None]
    n = 1 + sum(v < value if low else v > value for v in vals)
    return ('T-' if vals.count(value)>1 else '')+f'{n}/30'

def write_csv(path, records):
    with path.open('w',encoding='utf-8',newline='') as f:
        fields = list(dict.fromkeys(k for r in records for k in r))
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        w.writerows(records)

def historical(slug):
    txt=(SEASON/'data'/f'{slug}.md').read_text(encoding='utf-8')
    section=txt.split('## Team metrics\n',1)[1].split('## Offensive play types',1)[0]
    return section[section.index('| Metric'):].strip(),txt

def preseason(a):
    t=next(r for r in NBA if r['TEAM_ID']==TEAM_IDS[a])
    b=next(r for r in TB if r['TEAM_ID']==TEAM_IDS[a])
    out=['| Metric | 2026-27 preseason value | NBA-team rank |','|---|---:|---:|']
    for label,key,low,pct,dec in [('ORtg','OFF_RATING',False,False,1),('DRtg','DEF_RATING',True,False,1),('Pace /48','PACE',False,False,2),('eFG%','EFG_PCT',False,True,1),('TOV%','TM_TOV_PCT',True,True,1),('ORB%','OREB_PCT',False,True,1),('AST%','AST_PCT',False,True,1)]:
        v=t[key]
        flag=' †' if key=='EFG_PCT' and t['TEAM_ID'] in TEAM_CONFLICTS else ''
        out.append(f'| {label} | {fmt(v*100 if pct and v is not None else v,dec)}'+('%' if pct else '')+flag+f' | {rank(key,v,low)} |')
    if t['TEAM_ID'] in TEAM_CONFLICTS:
        conflict=TEAM_CONFLICTS[t['TEAM_ID']]
        out.append(f"\n† **Unresolved source disagreement:** eFG% is {conflict['dashboard']*100:.1f}% in the advanced dashboard versus {conflict['log_calculation']*100:.2f}% calculated from team-game FGM/3PM/FGA. GP matches. The displayed rank is the dashboard rank only; these are not corroborating measurements. See the [discrepancy ledger](../../research/2026-10-19-preseason/SOURCE-RECONCILIATION.md).")
    return '\n'.join(out), t

def select_players(a,cfg):
    roster=STATE['teams'][a]['roster']
    current=[p for p in PB if p['TEAM_ABBREVIATION']==a and str(p['PLAYER_ID']) in roster]
    chosen=sorted(current,key=lambda p:p['MIN'],reverse=True)[:7]
    for token in cfg['players']:
        matches=[p for p in current if token.lower() in p['PLAYER_NAME'].lower()]
        assert len(matches)<=1,(a,token,matches)
        if matches and matches[0] not in chosen: chosen.append(matches[0])
    return current,chosen

def player_table(a,cfg):
    current,chosen=select_players(a,cfg)
    out=['| Current-roster player | GP | MPG | PTS/g | FGA/g | 3PA/g | REB/g | AST/g | 3PM/3PA totals |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for p in chosen:
        logs=[r for r in LP if r['TEAM_ID']==TEAM_IDS[a] and r['PLAYER_ID']==p['PLAYER_ID']]
        triples='missing' if not logs or any(r[k] is None for r in logs for k in ['FG3M','FG3A']) else f"{sum(r['FG3M'] for r in logs)}/{sum(r['FG3A'] for r in logs)}"
        differences=PLAYER_CONFLICTS.get((p['TEAM_ID'],p['PLAYER_ID']),{})
        out.append('| '+p['PLAYER_NAME']+' | '+str(p['GP'])+' | '+' | '.join(fmt(p[k])+(' †' if k in differences else '') for k in ['MIN','PTS','FGA','FG3A','REB','AST'])+' | '+triples+' |')
    conflicts=[]
    for p in chosen:
        d=PLAYER_CONFLICTS.get((p['TEAM_ID'],p['PLAYER_ID']),{})
        if d:
            conflicts.append(p['PLAYER_NAME']+': '+', '.join(f"{k} {v['dashboard']:.1f} dashboard / {v['log_mean']:.2f} log mean" for k,v in d.items()))
    if conflicts:
        out.append('\n† **Unresolved count discrepancies beyond rounding.** '+ '; '.join(conflicts)+'. GP agrees, but counts disagree. Preserve the source-specific values; do not use a flagged rate as a resolved projection input. MPG retains the dashboard’s decimal precision; integer-minute logs cannot verify it exactly. [Full comparison](../../research/2026-10-19-preseason/SOURCE-RECONCILIATION.md).')
    absent=[n for pid,n in STATE['teams'][a]['roster'].items() if not any(str(p['PLAYER_ID'])==pid for p in current)]
    if absent: out.append('\nCurrent-roster players with **no preseason appearance in this capture**: '+', '.join(absent)+'. Rates are unavailable, not 0.0; this does not identify an injury or establish opening availability.')
    return '\n'.join(out)

def profile(a,cfg):
    slug=SLUG[a]
    oldtable,data=historical(slug)
    pretable,t=preseason(a)
    name=t['TEAM_NAME']
    window=re.search(r'\*\*Stats window:\*\* (.+)',data).group(1)
    report_sources='\n'.join(f"- [{SOURCES[s]['publisher']}, {SOURCES[s]['date']}]({SOURCES[s]['url']}): {SOURCES[s]['use']} [S{s}]." for s in cfg['sources'])
    return f'''# {name} — Tactical Identity (2026-27)
_Data: data/{slug}.md fetched {FETCH}, stats window {window} Last reviewed {REVIEW}. Evidence cutoff: 2026-10-19; this is the dated preseason preparation snapshot, not an October 21 availability refresh. Separate evidence: 2026-27 preseason, {t['GP']} team games, captured 2026-10-19 at 12:10–12:12 ET (UTC−04:00)._

[Opening-season index](OPENING-SEASON-INDEX.md) · [Generated historical data](data/{slug}.md) · [Evidence and source ledger](../../research/2026-10-19-preseason/EVIDENCE-LEDGER.md)

## Offensive Philosophy

{cfg['offense']}

**Historical baseline — {window}** These are the old team's outcomes, not 2026-27 regular-season results. Quality rank 1 is best; style rank 1 is highest. Historical incoming-player lines can span multiple teams and are not automatically samples with this team.

{oldtable}

**Preseason evidence — {t['GP']} team games, full captured sample.** Ranks below are recomputed among the 30 NBA teams: 1 = highest except DRtg/TOV%, where 1 = lowest. Ties use competition ranks on the source values. Ratings are points per 100 possessions; pace is possessions per 48. These samples are not adjusted for opponent, lineup strength or garbage time. London is excluded from the rank population, but Portland's London exhibition stays in Portland's disclosed totals.

{pretable}

{cfg['preseason']}

## Defensive Scheme

Head coach: **{STATE['teams'][a]['head_coach']}**, from the {FETCH} NBA roster/coaching capture. {cfg['defense']}

## Key Rotation

{cfg['rotation']}

**Observed opportunity, not an opening depth chart.** Selected current-roster participants below; per-game rates are NBA dashboard values over each player's GP. Exact three-point totals are separately summed from captured player logs. † marks unresolved dashboard/log disagreements, not a blended statistic; unmarked counts agree within source rounding. Full current/removed-player tables and every captured appearance are in the [supporting evidence](../../research/2026-10-19-preseason/EVIDENCE-LEDGER.md#reproducible-supporting-tables). Selection combines the seven highest preseason MPG with players material to the team-specific questions; no performance cutoff is applied.

{player_table(a,cfg)}

## Exploitable Weaknesses

{cfg['weaknesses']}

## Prop-relevant notes

{cfg['props']}

**Opening checks retained from the October 19 cutoff:** {cfg['checks']} These checks were not refreshed on October 21. Preseason participation is evidence of an appearance, not unrestricted clearance; absence alone supplies no diagnosis. No opening-night official injury report or confirmed closing lineup is established by this profile.

## Sources

- [Generated team data](data/{slug}.md), NBA API, fetched {FETCH}: historical window above; roster, departures and coach captured for 2026-27. This generated file was not hand-edited.
- [NBA Stats preseason captures and log provenance](../../research/2026-10-19-preseason/EVIDENCE-LEDGER.md), retrieved 2026-10-19 at 12:10:44–12:11:58 ET (UTC−04:00): 2026-27 `Pre Season` team/player dashboards and game logs; exact timestamps, parameters and hashes retained.
{report_sources}
- Reporting was inspected in the 2026-10-19 research session; exact web access times were not recorded. Synthesis and conditional mechanisms above are analyst interpretations. Unsourced coverage labels remain UNVERIFIED. This identity contains no forecast, pick or claim about market value.
'''

def support():
    out=HERE/'support'
    out.mkdir(exist_ok=True)
    for a in TEAMS:
        current=STATE['teams'][a]['roster']
        prs=[dict(p,current_roster=str(p['PLAYER_ID']) in current) for p in PB if p['TEAM_ABBREVIATION']==a]
        prs += [dict(PLAYER_ID=pid,PLAYER_NAME=n,TEAM_ABBREVIATION=a,current_roster=True,GP=0,participation='no captured appearance; rates missing') for pid,n in current.items() if not any(str(p['PLAYER_ID'])==pid for p in prs)]
        write_csv(out/f'{a}-players.csv',prs)
        write_csv(out/f'{a}-player-games.csv',[dict(p,current_roster=str(p['PLAYER_ID']) in current) for p in LP if p['TEAM_ABBREVIATION']==a])
        write_csv(out/f'{a}-team-games.csv',[p for p in LT if p['TEAM_ABBREVIATION']==a])
    write_csv(out/'nba-preseason-team-metrics.csv',[dict(t,**{f'{k}_NBA_RANK':rank(k,t[k], k in ['DEF_RATING','TM_TOV_PCT']) for k in ['OFF_RATING','DEF_RATING','PACE','EFG_PCT','TM_TOV_PCT','OREB_PCT','AST_PCT']}) for t in NBA])
    differences=[]
    for p in PB:
        for k,d in PLAYER_CONFLICTS.get((p['TEAM_ID'],p['PLAYER_ID']),{}).items():
            differences.append(dict(kind='player',team=p['TEAM_ABBREVIATION'],player_id=p['PLAYER_ID'],player=p['PLAYER_NAME'],field=k,dashboard_value=d['dashboard'],log_value=d['log_mean'],dashboard_gp=p['GP'],log_gp=sum(g['TEAM_ID']==p['TEAM_ID'] and g['PLAYER_ID']==p['PLAYER_ID'] for g in LP),current_roster=str(p['PLAYER_ID']) in STATE['teams'].get(p['TEAM_ABBREVIATION'],{}).get('roster',{}),resolution='UNRESOLVED; source-specific values retained'))
    for a,tid in TEAM_IDS.items():
        if tid in TEAM_CONFLICTS:
            d=TEAM_CONFLICTS[tid]
            differences.append(dict(kind='team',team=a,field='EFG_PCT',dashboard_value=d['dashboard'],log_value=d['log_calculation'],resolution='UNRESOLVED; dashboard rank remains source-specific'))
    write_csv(out/'source-discrepancies.csv',differences)
    summary=['# Source reconciliation — October 19 preseason captures','','Reviewed 2026-10-21. Evidence cutoff remains 2026-10-19. No newer games, injuries or lineups were fetched.','','The independent check found genuine upstream disagreements, not only display rounding. All dashboard/log player GP match; player count rates nonetheless differ in the fields listed below. Team GP also match, while six advanced-dashboard eFG% values disagree with team-game FGM/3PM/FGA calculations. The captures were seconds apart; no source revision explanation or authoritative correction was available. The cause remains **UNRESOLVED**.','','Profile per-game opportunity columns retain dashboard values; exact 3PM/3PA totals retain their separate game-log origin. Conflicted cells and affected team eFG% are marked †, with source-specific numerical alternatives beside each table. No endpoint is silently preferred as verified truth, and no average or range blends them. Unflagged count rates agree within 0.05 per game (one-decimal display tolerance), team eFG% within 0.0005 (three-decimal source tolerance). MPG is not equality-tested against integer-minute logs because its precision differs.','','Do not use a conflicted rate as a resolved model input. The qualitative interpretation may discuss the common direction where both sources support it, but the numerical disagreement must remain attached. Rankings describe the advanced dashboard only; none is recalculated by mixing log and dashboard eFG%.','','[Complete field-by-field comparison](support/source-discrepancies.csv) · [Raw capture provenance](EVIDENCE-LEDGER.md)','','| Team | Players with one or more count conflicts | Conflicting player fields | Advanced eFG% dashboard / team-log calculation |','|---|---:|---:|---|']
    for a in [x for batch in BATCHES.values() for x in batch]:
        prs=[r for r in differences if r['kind']=='player' and r['team']==a]
        ts=[r for r in differences if r['kind']=='team' and r['team']==a]
        summary.append(f"| {a} | {len(set(r['player_id'] for r in prs))} | {len(prs)} | "+(f"{ts[0]['dashboard_value']*100:.1f}% / {ts[0]['log_value']*100:.2f}%" if ts else 'agrees within source precision')+' |')
    summary.extend(['','Examples: Tatum AST 5.0 dashboard versus 5.50 log mean; Pritchard AST 9.0 versus 8.50; Jokić PTS 10.0 versus 10.60. These are not explainable by one-decimal rounding. Raw captures and generated historical data remain unchanged. Historical 2025-26 statistical tables are a separate release and were not overwritten to solve these preseason conflicts.'])
    (HERE/'SOURCE-RECONCILIATION.md').write_text('\n'.join(summary)+'\n',encoding='utf-8')

def index():
    out=['# 2026-27 NBA opening-season profile index','','Last reviewed: 2026-10-19. **30/30 authored profiles complete across six division batches.**','','Historical data: 2025-26 regular season, 82 games per team. Roster/coaching snapshot: '+FETCH+'. Preseason captures: 2026-10-19, 12:10–12:12 ET (UTC−04:00). No 2026-27 regular-season games were available. These are preseason preparation profiles, not a league-wide opening-night availability clearance.','','[Source/evidence ledger and reproducible supporting tables](../../research/2026-10-19-preseason/EVIDENCE-LEDGER.md) · [Build verification](../../research/2026-10-19-preseason/VERIFICATION.md) · [Season freshness inventory](MANIFEST.md)','','## Six completed batches','']
    for batch,abbrs in BATCHES.items():
        out.extend([f'### {batch} — complete ({len(abbrs)}/5)','','| Team profile | Reason for revision | Remaining opening check |','|---|---|---|'])
        out.extend(f"| [{next(t['TEAM_NAME'] for t in NBA if t['TEAM_ID']==TEAM_IDS[a])}]({SLUG[a]}.md) | {TEAMS[a]['reason']} | {TEAMS[a]['checks']} |" for a in abbrs)
        out.append('')
    out.extend(['## Conflicts resolved and limits retained','','- The freshly fetched generated layer still describes 2025-26 regular-season performance. Each profile separates that baseline from 2026-27 exhibition evidence. Incoming-player historical lines are not relabeled as games for the new club.','- Preseason rankings use 30 NBA team IDs, excluding London from the ranking denominator; Portland retains its London game. Exhibition results remain unadjusted.','- Observed lineups are dated observations. Knicks reserves in the October 13 loss and Philadelphia absences in the Boston loss weaken simple team-rating comparisons. A trial start is not an opening designation.','- Later preseason appearances supersede blanket early absences for Tatum, Mikel Brown, Suggs and Jalen Williams. They do not confirm unrestricted workloads.','- Washington historical team attribution and Philadelphia/Cleveland/Minnesota additive-usage claims were corrected. Individual historical usage percentages cannot be summed into a shared-lineup possession budget.','- Indiana injury narrative takes precedence over a contradictory projected-lineup widget. Unavailable Denver sixth-man and Phoenix injury-story text was not promoted to fact.','- All-roster CSVs preserve cut participants as such; only current-roster participants enter the selected opportunity tables. Actual zero performances remain zero; no-appearance rates remain missing.','- Coverage frequency, opening injury reports, current minute limits and closing units remain to be checked. New-coach intent and box-score outcomes do not verify execution of a named coverage.','','## Maintenance','','After opening night, refresh generated data through the documented updater, inspect the new role/availability evidence, revise contradicted hypotheses and regenerate freshness inventories. Preserve this dated preseason evidence package.'])
    out.insert(out.index('## Conflicts resolved and limits retained')+2,'- The independent October 21 audit found genuine dashboard/log count disagreements beyond rounding. Affected values retain both source-specific figures with † markers; see [source reconciliation](../../research/2026-10-19-preseason/SOURCE-RECONCILIATION.md). These remain unresolved data warnings, not passed equality checks.')
    rendered='\n'.join(out)+'\n'
    rendered=rendered.replace('Last reviewed: 2026-10-19.','Last reviewed: 2026-10-21; evidence cutoff: 2026-10-19.')
    rendered=rendered.replace('No 2026-27 regular-season games were available.','No 2026-27 regular-season games were available at the October 19 cutoff. No October 21 availability or post-opening refresh was performed.')
    (SEASON/'OPENING-SEASON-INDEX.md').write_text(rendered,encoding='utf-8')

def ledger():
    out=['# Opening-season evidence ledger — 2026-10-19','','## Scope and timestamps','','Season: 2026-27. Profile review date: 2026-10-19. Display timezone: America/Indianapolis (UTC−04:00). The research handoff preserves report inspection from this session; no exact web access timestamps are invented. Report effective dates below remain distinct from retrieval and filesystem modification. No extra live injury sweep or forecast was run during authoring.','','## Local evidence used','','| Path | Source window / purpose | Captured / reviewed | Modified (ISO local) | SHA-256 |','|---|---|---|---|---|']
    from datetime import datetime
    from zoneinfo import ZoneInfo
    captures=json.loads((HERE/'fetch-status.json').read_text())
    stamps={r['name']+'.json':r['retrieved_at'] for r in captures}
    for f in ['logs_P.json','logs_T.json']: stamps[f]=json.loads((HERE/f).read_text())['retrieved_at']
    paths=[HERE/f for f in stamps]+[STATE_PATH,SEASON/'CHANGES.md',SEASON/'schedule.md',HERE/'BUILD-HANDOFF.md',ENGINE/'NBA-OPERATING-GUIDE.md',ENGINE/'nba_qualitative_metrics.md',ENGINE.parent/'AGENTS.md']+list((SEASON/'data').glob('*.md'))+[ENGINE.parent/'_core_kb'/f for f in ['00-README-INDEX.md','07-reasoning-discipline-and-guardrails.md','09-pre-bet-checklist.md','11-llm-operating-guide.md']]
    for p in paths:
        rel=p.relative_to(ENGINE.parent).as_posix()
        purpose='2026-27 Pre Season; request parameters embedded' if p.name in stamps else ('2025-26 regular season, 82 GP; current 2026-27 roster/coach' if p.parent==SEASON/'data' or p==STATE_PATH else 'guidance, schedule/update context or research provenance; not a performance forecast')
        captured=stamps.get(p.name,FETCH if p.parent==SEASON/'data' or p==STATE_PATH or p.name in ['CHANGES.md','schedule.md'] else 'reviewed 2026-10-19')
        out.append(f'| `{rel}` | {purpose} | {captured} | {datetime.fromtimestamp(p.stat().st_mtime,ZoneInfo("America/Indianapolis")).isoformat()} | `{sha(p)}` |')
    out.extend(['','## Reporting ledger','','All reports below were inspected by the research agent in the October 19 session and carried forward through [BUILD-HANDOFF.md](BUILD-HANDOFF.md). Their publication/effective dates are retained. A later official report may supersede an injury fact. No new source retrieval time is claimed. Narrow source contributions are deliberately brief across the profiles, index and ledger.','','| ID | Source and effective date | Profiles | Source-use ceiling |','|---|---|---|---|'])
    for s,r in SOURCES.items():
        teams=', '.join(a for a,c in TEAMS.items() if s in c['sources'])
        out.append(f"| S{s} | [{r['publisher']}, {r['date']}]({r['url']}) | {teams} | {r.get('limit',200)} words across deliverables |")
    out.extend(['','## Reproducible supporting tables','','[Build inputs and authored synthesis](team_synthesis.py) feed [the local renderer](build_profiles.py). The renderer never fetches, overwrites raw captures or edits generated `data/*.md`. Dashboard per-game counts are reported as supplied, including source rounding. Exact three-point totals come from LeagueGameLog. No-appearance roster rows have GP=0 but blank rate cells, not fabricated zero rates. An actual logged zero is retained.','','[30-team preseason table with recomputed ranks](support/nba-preseason-team-metrics.csv). Rank 1 = highest except DRtg and turnover rate, where 1 = lowest. Competition ties are based on the captured unrounded fields. Original endpoint ranks include London and are not used. Portland includes its London exhibition; no opponent is removed from its totals.','','| Team | Full player dashboard plus roster membership | Individual appearances | Team appearances |','|---|---|---|---|'])
    out.extend(f'| {a} | [players](support/{a}-players.csv) | [player games](support/{a}-player-games.csv) | [team games](support/{a}-team-games.csv) |' for a in TEAMS)
    out.extend(['','## Statistical and interpretive limits','','Preseason GP ranges from three to six team games, with different player samples. Ratings, pace and per-game opportunity are descriptive and neither schedule-adjusted nor lineup-adjusted. Appearance averages do not include DNPs as zero games. No historical hit rate is converted into a probability. No five-man on/off or tracking coverage frequency was collected. A scoring or pick-and-roll outcome cannot identify the coverage faced. Roster membership does not confirm contract hierarchy, opening starters or health.','','Unavailable full-text leads (Denver sixth-man designation, Phoenix Williams timeline, several player-page iframe blurbs) are excluded from affirmative current claims. For the Utah prose/log discrepancy, numeric values use the inspected NBA game logs; no conflicting prose statistic is copied. [Verification and preservation checks](VERIFICATION.md).'])
    out.extend(['','## Upstream source disagreements','','The October 21 validation found genuine count differences between the October 19 dashboards and game logs. They are retained as unresolved warnings with source-specific values and affected profile cells marked †. [Source reconciliation](SOURCE-RECONCILIATION.md) provides the complete comparison; no newer games or live availability were fetched.'])
    rendered='\n'.join(out)+'\n'
    rendered=rendered.replace('Profile review date: 2026-10-19.','Profile review/validation date: 2026-10-21; source-effective cutoff: 2026-10-19.')
    (HERE/'EVIDENCE-LEDGER.md').write_text(rendered,encoding='utf-8')

def main():
    # Preserve hashes before the first authored change; archived identities already exist.
    before=HERE/'prebuild-hashes.json'
    if not before.exists():
        paths=list((SEASON/'data').glob('*.md'))+[STATE_PATH,SEASON/'CHANGES.md',SEASON/'schedule.md']+[HERE/f for f in ['teams_base.json','teams_advanced.json','players_base.json','players_advanced.json','logs_P.json','logs_T.json']]
        before.write_text(json.dumps({'preserve':{str(p.relative_to(ENGINE.parent)):sha(p) for p in paths},'identities':{SLUG[a]:sha(SEASON/(SLUG[a]+'.md')) for a in TEAM_IDS}},indent=2),encoding='utf-8')
    targets=sys.argv[1:] or list(TEAMS)
    for a in targets:
        (SEASON/(SLUG[a]+'.md')).write_text(profile(a,TEAMS[a]),encoding='utf-8')
        print(a,'authored',SLUG[a])
    if len(TEAMS)==30:
        support();index();ledger()

if __name__=='__main__':main()
