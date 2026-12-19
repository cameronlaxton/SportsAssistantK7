"""Apply the Week 5 refresh, preserving the completed Week 4 profiles first.

Publication is staged: all 32 profiles, the index, the pre-registered hypotheses and the
converted JSON are rendered into a staging directory and audited there; only a complete,
passing set replaces the active files, and active-release.json then records the hash of
every published file plus the evidence and source manifest it was built from.

Hypothesis scoring keeps two things apart: whether one selected directional EPA
component moved the expected way, and whether the stated mechanism was tested (it is
not, without compatible charting, so it stays Inconclusive). Upcoming levers are
screened against compatible league baselines and saved with their falsifiers in
week5-hypotheses.json before the game.
"""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from pathlib import Path
from statistics import mean
import csv
import hashlib
import json
from capture_lib import page_for
import os
import re
import shutil
import sys
import tempfile
from build_oct3_refresh import text_lines, normalized_name
from build_week5_refresh import capture, game_rates
from capture_lib import atomic_write_text, release_manifest, sha256_file
from fetch_profile_sources_oct3 import DOMAINS

ROOT=Path(__file__).resolve().parent
PROFILES=ROOT.parent
ENGINE=PROFILES.parent.parent
ARCHIVE=PROFILES/'archive/week-4'
DATA=json.loads((ROOT/'week5-refresh-evidence.json').read_text(encoding='utf-8'))
MANIFEST={r['key']:r for r in json.loads((ROOT/'week5-source-manifest.json').read_text(encoding='utf-8'))}
METHOD='sources/WEEK5-VERIFICATION.md'
HYPOTHESES='sources/week5-hypotheses.json'
# Equal-weight 32-team means of the displayed Sumer values: the compatible baseline for
# comparing one team's cumulative Sumer EPA/pass or EPA/rush with another's.
LEAGUE={side:{v:mean(float(t[side]['epa_'+v]['value']) for t in DATA.values()) for v in ('pass','rush')} for side in ('offense','defense')}
NEXT_GAME={'pass':('EPA/dropback','dropbacks',20),'rush':('EPA/designed run','designed runs',15)}
PBP='https://github.com/nflverse/nflverse-data/releases/tag/pbp'
FTN='https://github.com/nflverse/nflverse-data/releases/tag/ftn_charting'
PRACTICE={'Full Participation in Practice':'FP','Limited Participation in Practice':'LP','Did Not Participate In Practice':'DNP'}

# The first metric is the principal EPA component of the old hypothesis. Pressure
# mechanisms cannot be tested from sacks or EPA and remain inconclusive.
# tuple: own/opponent, pass/run/play/pressure, expected-positive, minimum sample.
BEST={
 'ARI':('own','pass',True,25),'ATL':('opp','run',False,15),'BAL':('own','pass',True,20),'BUF':('own','run',True,15),
 'CAR':('own','pass',True,20),'CHI':('opp','pass',False,25),'CIN':('opp','run',False,15),'CLE':('opp','pressure',False,20),
 'DAL':('own','pass',True,20),'DEN':('opp','pressure',False,20),'DET':('opp','pressure',False,25),'GB':('opp','pass',False,25),
 'HOU':('own','pass',True,20),'IND':('own','pass',True,20),'JAX':('opp','pass',False,20),'KC':('opp','run',False,15),
 'LV':('opp','pressure',False,20),'LAC':('opp','run',False,15),'LA':('opp','pass',False,25),'MIA':('opp','run',False,15),
 'MIN':('opp','pass',False,25),'NE':('opp','pass',False,20),'NO':('own','pass',True,20),'NYG':('own','pass',True,20),
 'NYJ':('opp','run',False,15),'PHI':('own','run',True,15),'PIT':('opp','pressure',False,20),'SF':('own','run',True,15),
 'SEA':('opp','pressure',False,25),'TB':('opp','run',False,15),'TEN':('own','run',True,15),'WAS':('own','run',True,15),
}
WORST={
 'ARI':('opp','pass',True,25),'ATL':('own','pass',False,20),'BAL':('own','pressure',False,20),'BUF':('own','pressure',False,20),
 'CAR':('own','pressure',False,20),'CHI':('opp','pass',True,25),'CIN':('own','pass',False,20),'CLE':('own','pressure',False,20),
 'DAL':('opp','pass',True,20),'DEN':('opp','pass',True,20),'DET':('opp','pass',True,25),'GB':('own','run',False,15),
 'HOU':('opp','pass',True,20),'IND':('opp','pass',True,20),'JAX':('own','play',False,30),'KC':('own','pressure',False,20),
 'LV':('own','run',False,15),'LAC':('own','pass',False,20),'LA':('opp','run',True,15),'MIA':('own','pass',False,20),
 'MIN':('own','pass',False,25),'NE':('own','pass',False,20),'NO':('own','run',False,15),'NYG':('own','pressure',False,20),
 'NYJ':('own','pressure',False,20),'PHI':('own','pass',False,20),'PIT':('own','pressure',False,20),'SF':('own','pressure',False,20),
 'SEA':('own','run',False,15),'TB':('own','pass',False,20),'TEN':('opp','pass',True,20),'WAS':('opp','run',True,15),
}
# Literal previously stated cutoffs; separate from a directional hypothesis verdict.
THRESHOLDS={'ARI':(0.0,'le'),'ATL':(0.0,'gt'),'BAL':(0.0,'le'),'BUF':(0.0,'le'),'CAR':(0.0,'le'),
 'CHI':(.10,'gt'),'CIN':(0.0,'gt'),'DAL':(0.0,'le'),'GB':(0.0,'gt'),'HOU':(0.0,'le'),'IND':(0.0,'le'),
 'JAX':(.20,'gt'),'KC':(0.0,'gt'),'LAC':(0.0,'gt'),'LA':(.10,'gt'),'MIA':(0.0,'gt'),'MIN':(.05,'gt'),
 'NE':(.20,'gt'),'NO':(0.0,'le'),'NYG':(0.0,'le'),'NYJ':(.10,'gt'),'PHI':(0.0,'le'),'SF':(-.10,'le'),
 'TB':(0.0,'gt'),'TEN':(0.0,'le'),'WAS':(0.0,'le')}
SECONDARY={'ARI':('opp','pass',-.10,'le',25),'GB':('own','run',.05,'gt',15),'MIN':('own','pass',0,'gt',25),'SEA':('own','run',.05,'gt',15)}

# Concise factual extraction from saved NFL injury reports. Sunday injuries are
# observations from the completed game, not Week 5 OUT designations.
SUNDAY={
 'ARI':'Paris Johnson Jr. (biceps), Isaiah Adams (ankle), Andrew Wingard and Hunter Long (knee).',
 'BAL':'Marlon Humphrey left with a calf injury.',
 'BUF':'DJ Moore (shoulder), Ed Oliver (knee), Dee Alford (ankle), Te’Cory Couch (hamstring).',
 'CAR':'Monroe Freeling left with a knee injury.',
 'CHI':'Kyle Monangai injured his thumb.',
 'CIN':'Ja’Marr Chase left with a concussion.',
 'DEN':'Patrick Surtain II (ankle), Riley Moss (ribs), Pat Bryant (ankle).',
 'DET':'Rock Ya-Sin left with a hamstring injury.',
 'GB':'Edgerrin Cooper (Achilles; season-ending injury suspected), Brandon Cisse (neck/concussion evaluation).',
 'HOU':'Jaylin Smith left with a hamstring injury.',
 'JAX':'Caleb Ransaw left with a knee injury.',
 'KC':'Rashee Rice (hamstring); Tyquan Thornton (dislocated ankle, out indefinitely).',
 'LV':'Jalen Nailor left with a concussion.',
 'LAC':'Ladd McConkey (foot), Joe Alt (neck), Rashawn Slater (ankle), Donte Jackson (hamstring).',
 'LA':'Konata Mumpfield left with a shoulder injury.',
 'MIA':'Reese Taylor left with a quad injury.',
 'MIN':'Donovan Jackson (knee), Christian Darrisaw (concussion evaluation).',
 'NE':'Mack Hollins (calf), Eli Raridon (ankle).',
 'NYG':'Braxton Berrios (foot), Chauncey Golston, Jason Pinnock.',
 'NYJ':'Braiden McGregor left with a chest injury.',
 'PHI':'Jonathan Greenard (ankle), Quinyon Mitchell (knee); Lane Johnson was inactive for personal reasons.',
 'SF':'Kyle Juszczyk (knee), Upton Stout (shoulder).',
 'SEA':'Leonard Williams left late in the game.',
 'TB':'SirVocea Dennis left with an ankle injury.',
 'WAS':'Charles Omenihu (groin), Jaylin Lane (ankle), Tyler Owens (hamstring).',
}
NEWS={
 'BAL':[('01','Lamar Jackson injured his ankle and was replaced by Tyler Huntley; reported day to day. The Week 5 starter requires confirmation.')],
 'WAS':[('02','Marcus Mariota injured his right knee; Athan Kaliakmanis replaced him. Jayden Daniels has been sidelined by an elbow injury. Confirm the Week 5 starter.')],
 'PHI':[('00','Saquon Barkley is week to week with a hamstring injury; Tank Bigsby is headed to IR for core-muscle surgery. Week 5 running-back availability and redistribution require confirmation.')],
 'TB':[('12','Baker Mayfield was reported to miss at least three weeks from September 28 with a thumb injury; Jalon Daniels replaced him. Use a replacement-QB prior.')],
 'MIA':[('14','De’Von Achane is out for the season with a torn ACL and was placed on IR. His cumulative rushing/receiving line is historical.')],
 'NYG':[('15','Brian Burns is out for the season with a torn ACL. This primary report supersedes the prior unresolved absence flag.')],
 'SF':[('21','Nick Bosa was reported to miss multiple weeks with a calf injury on September 25; a return remains unconfirmed.')],
 'CAR':[('13','Jaycee Horn was reported out indefinitely with a quad injury on September 28; a return remains unconfirmed.')],
 'NO':[('08','New Orleans placed Travis Etienne on IR on October 1; his historical usage is not an availability claim.')],
}

def signed(x):return f'{float(x):+.2f}'
def lookup_injury(e,name):return next((r for r in e['injuries_week4'] if normalized_name(r['name'])==normalized_name(name)),None)
def historical_status(r):
    return f"{r['position']} {r['name']}: {r['game_status'].upper() or 'no game designation'} / {PRACTICE.get(r['practice'],r['practice']) or 'practice unlisted'} ({r['injury'] or 'injury not specified'})"

def selected_metric(e,spec):
    side,vector,positive,minimum=spec
    g=e['week4' if side=='own' else 'opponent_week4']
    if vector=='pressure':return None,None,'pressure rate',minimum
    val=g['epa_play' if vector=='play' else vector+'_epa']
    n=g['plays' if vector=='play' else vector+'_n']
    label={'pass':'EPA/dropback','run':'EPA/designed run','play':'EPA/play'}[vector]
    return val,n,('Own ' if side=='own' else 'Opponent ')+label,minimum

def scorecard(e,kind):
    """Directional-component result and mechanism status, reported separately."""
    spec=(BEST if kind=='best' else WORST)[e['code']]
    prior=e['prior']['Primary Matchup Advantage' if kind=='best' else 'Primary Matchup Risk']
    val,n,label,minimum=selected_metric(e,spec)
    if val is None:
        component='not tested';observed='fresh game-specific pressure charting is UNVERIFIED; sacks and EPA do not test a pressure mechanism.'
    elif n<minimum:
        component='insufficient sample';observed=f'{label} {val:+.3f} on {n} plays, below the {minimum}-play minimum; no directional result.'
    else:
        component='supported' if ((val>0) if spec[2] else (val<=0)) else 'contradicted'
        observed=(f'{label} {val:+.3f} on {n} plays (nflverse; expected {"positive" if spec[2] else "at or below zero"}; minimum {minimum}). '
                  'The sign tests one selected EPA component; charting, availability and causal attribution are not established, so it neither confirms nor falsifies the hypothesis.')
    return f'Directional component **{component}**; mechanism **Inconclusive**. Prior: {prior} Observed: {observed}'

def falsifiers(e):
    code=e['code'];pieces=[]
    if code not in THRESHOLDS:pieces.append('Primary pressure-rate falsifier **Inconclusive / UNVERIFIED**: no fresh compatible game pressure numerator.')
    else:
        val,n,label,minimum=selected_metric(e,BEST[code]);cut,op=THRESHOLDS[code]
        triggered=(val<=cut if op=='le' else val>cut)
        result='Inconclusive (sample below minimum)' if n<minimum else 'Triggered' if triggered else 'Not triggered'
        pieces.append(f'Primary directional cutoff: **{result}**; {label} {val:+.3f}, {n} plays, cutoff {"≤" if op=="le" else ">"}{cut:+.2f}, minimum {minimum}.')
    if code in SECONDARY:
        side,vector,cut,op,minimum=SECONDARY[code]
        val,n,label,_=selected_metric(e,(side,vector,True,minimum))
        triggered=(val<=cut if op=='le' else val>cut)
        state='Inconclusive (sample below minimum)' if n<minimum else 'Triggered' if triggered else 'Not triggered'
        pieces.append(f'Secondary cutoff: **{state}**; {label} {val:+.3f}, {n} plays, cutoff {"≤" if op=="le" else ">"}{cut:+.2f}, minimum {minimum}.')
    pieces.append('Literal Sumer EPA/pass or EPA/rush tests remain UNVERIFIED where the old wording named those series; nflverse dropbacks/designed runs are disclosed proxies. A triggered cutoff contradicts only the directional component; a cutoff not triggering does not confirm the hypothesis.')
    return ' '.join(pieces)

def nflverse_baselines():
    """Play-weighted Weeks 1-4 league nflverse EPA per dropback / designed run (same filters as Section 0)."""
    rows=[r for r in csv.DictReader(capture('nflverse-pbp').open(encoding='utf-8'))
          if r['season']=='2026' and r['season_type']=='REG' and r['week'] in ('1','2','3','4')]
    g=game_rates(rows)
    return {'pass':g['pass_epa'],'rush':g['run_epa'],'pass_n':g['pass_n'],'rush_n':g['run_n']}

def opponent_of(e):
    g=e['next_after_bye'] if e['bye'] else e['upcoming']
    return DATA[(g['home'] if g['away']==e['team'] else g['away']).lower().replace(' ','-')]

def opportunity(off_team,def_team,v):
    """Offense above the league mean plus defense allowed above the league mean, one vector."""
    return (float(off_team['offense']['epa_'+v]['value'])-LEAGUE['offense'][v])+(float(def_team['defense']['epa_'+v]['value'])-LEAGUE['defense'][v])

def screening(e,oe):
    scores={'advantage':{v:opportunity(e,oe,v) for v in ('pass','rush')},'risk':{v:opportunity(oe,e,v) for v in ('pass','rush')}}
    return max(scores['advantage'],key=scores['advantage'].get),max(scores['risk'],key=scores['risk'].get),scores

def hypothesis_record(e,oe,baselines,now):
    best,risk,scores=screening(e,oe)
    g=e['next_after_bye'] if e['bye'] else e['upcoming']
    def lever(kind,vector,offense,defense):
        label,unit,minimum=NEXT_GAME[vector]
        return {'kind':kind,'vector':vector,'offense':offense['team'],'defense':defense['team'],
            'status':'screening candidate; football mechanism not established',
            'screening_scores':scores[kind],'sumer_league_baselines':{'offense':LEAGUE['offense'][vector],'defense_allowed':LEAGUE['defense'][vector]},
            'observable':f"{offense['team']} nflverse {label} in the next played game",
            'definition':'Week 4 nflverse EPA definitions in '+METHOD,
            'contradicted_if':f"at or below {baselines[vector]:+.4f} (nflverse Weeks 1-4 play-weighted league mean, {baselines[vector+'_n']} plays)",
            'threshold':baselines[vector],'minimum_sample':minimum,'sample_unit':unit,
            'note':'Clearing the threshold is directional support only; it neither confirms the mechanism nor calibrates a model.'}
    return {'team':e['team'],'code':e['code'],'registered_at':now,'game':{k:g[k] for k in ('id','home','away','time_utc')},
            'advantage':lever('advantage',best,e,oe),'risk':lever('risk',risk,oe,e)}

def fixture(e):
    g=e['next_after_bye'] if e['bye'] else e['upcoming'];team=e['team'];opp=g['away'] if team==g['home'] else g['home']
    venue=g['venue'];line=f"{'vs.' if team==g['home'] else 'at'} {opp}; {g['local_date']}, {g['local_time']} ET; {venue['name']}, {venue['city']}, {venue['country']}"
    if g['neutral_site']:line+=' (neutral site; home/away follows the NFL designation)'
    week=6 if e['bye'] else 5
    return (f'Week 5 **BYE**. Next scheduled fixture: Week 6 {line}' if e['bye'] else f'Week 5 {line}')+f'. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/week-{week}).'

def qb_line(e):
    entries=[]
    for q in e['quarterbacks']:
        r=q['sumer']
        if r:
            c=r['cells']; entries.append(f"{r['name']}: **{signed(c[3])} EPA/QB play**, {c[1]} cumulative QB plays, completion {c[9]}, aDOT {c[8]} yd, TTT {c[11]} s, scramble {c[6]}")
        else:entries.append(f"{q['pbp_name']}: current Sumer QB row UNVERIFIED (may be a non-QB passing play)")
    return '; '.join(entries)+'. Listed in descending Week 4 passer-use order; cumulative player exposure differs by player. [Sumer QB](https://sumersports.com/players/quarterback/).'

def qb_availability(e):
    q=e['quarterbacks'][0];name=q['sumer']['name'] if q['sumer'] else q['pbp_name']
    return f'Week 4 leading passer: {name}. Week 5 starter and game-day status **UNVERIFIED**; verify the latest practice report and the personnel updates below.'

def news_lines(e):
    result=[]
    if e['week5_practice']:
        groups=[]
        for status in ('DNP','LP','FP'):
            names=[r['name'] for r in e['week5_practice'] if r['practice']==status]
            if names:groups.append(status+': '+', '.join(names))
        result.append('- **Week 5 Estimated Practice (Monday October 5):** '+'; '.join(groups)+f'. [Official Monday report]({MANIFEST["official-tb-week5-monday"]["url"]}). Walkthrough estimates; final game designations remain pending. These supersede older practice statuses for listed players.')
    if e['code']=='DAL':
        result.append(f'- **Personnel Update (October 5):** Tyler Smith’s 21-day return-to-practice window is open; Week 5 activation remains undecided. T.J. Bass is still the first-listed LG in the captured chart. [Cowboys report]({MANIFEST["official-dal-smith-window"]["url"]}).')
    if e['code'] in ('DAL','PIT'):
        result.append(f'- **Roster Correction:** Joey Porter Jr. was traded from Pittsburgh to Dallas before Week 4. Any Pittsburgh injury-table row is historical; his current Dallas Monday practice estimate is FP. [Cowboys confirmation]({MANIFEST["official-dal-october-updates"]["url"]}).')
    if e['code'] in ('ATL','NO'):
        message='Divine Deablo and Samson Ebukam were available despite earlier QUESTIONABLE designations.' if e['code']=='ATL' else 'Travis Etienne and Kaden Elliss were unavailable.'
        result.append(f'- **Week 4 Final Availability (October 5):** {message} [Official Monday pregame report]({MANIFEST["official-atl-week4-actives"]["url"]}). Historical game availability, not a Week 5 designation.')
    if e['code'] in SUNDAY:
        url=MANIFEST['nfl-news-03']['url']
        result.append(f"- **Week 4 Game Injury Follow-up:** {SUNDAY[e['code']]} [NFL October 4 report]({url}). Week 5 practice/designations are pending; these are completed-game observations.")
    for key,message in NEWS.get(e['code'],[]):
        source=MANIFEST['nfl-news-'+key]
        t=page_for(ROOT, source).read_text();published=re.search(r'"datePublished"\s*:\s*"([^"]+)"',t)[1]
        local_date=datetime.fromisoformat(published.replace('Z','+00:00')).astimezone(timezone(timedelta(hours=-4))).date().isoformat()
        result.append(f'- **Personnel Update ({local_date} ET):** {message} [NFL report]({source["url"]}).')
    return result

def metrics_line(e,side):
    r=e[side]
    labels=['EPA/play','EPA/pass'+(' allowed' if side=='defense' else ''),'EPA/rush'+(' allowed' if side=='defense' else ''),'Provider success'+(' allowed' if side=='defense' else '')]
    keys=['epa_play','epa_pass','epa_rush','success']
    return ' | '.join(f"{label} **{r[k]['value'] if k=='success' else signed(r[k]['value'])} ({r[k]['rank']})**" for label,k in zip(labels,keys))+'; Weeks 1–4.'

def profile(e,now,baselines):
    slug=e['team'].lower().replace(' ','-');code=e['code'];old=(ARCHIVE/f'{slug}.md').read_text(encoding='utf-8');domain=DOMAINS[code]
    staff=e['prior_staff'].split('. Revalidated')[0]
    ctx=' '.join(text_lines(page_for(ROOT, MANIFEST[f'official-{code.lower()}-coaches']).read_text())).replace('’',"'")
    for name in staff.split(': ',1)[1].split(' / '):
        if name.startswith('no separate'):continue
        assert name.replace('’',"'") in ctx,(code,name,'staff not revalidated')
    coach_url=MANIFEST[f'official-{code.lower()}-coaches']['url'];depth_url=MANIFEST[f'official-{code.lower()}-depth']['url']
    g=e['week4'];res=e['week4_result'];o=e['offense'];d=e['defense'];s=e['sharp'];four=e['four_man']
    front=re.search(r'Nominal front \*\*(.*?)\*\*',old)[1]
    strongest=max(('pass','rush'),key=lambda v:float(o['epa_'+v]['value']));weakest=min(('pass','rush'),key=lambda v:float(o['epa_'+v]['value']))
    ol=[]
    for pos in ('LT','LG','C','RG','RT'):
        row=next((r for r in e['depth'] if r and r[0]==pos),None)
        name=row[1] if row and len(row)>1 and row[1] else 'UNVERIFIED';ir=lookup_injury(e,name)
        note=(f"Week 4 {ir['game_status'].upper() or 'no game designation'} / {PRACTICE.get(ir['practice'],ir['practice']) or 'practice unlisted'}" if ir else 'no Week 4 report row; Week 5 availability UNVERIFIED')
        ol.append(f'{pos} {name} ({note})')
    header=[f"## {e['team']} — Tactical & Metric Profile",'',
        f"- **Snapshot:** Updated {now} (Indianapolis EDT = UTC−4). Sample Window: 2026 Regular Season Weeks 1–4 (Record: {e['record']}). Four games remain a provisional, noise-dominated baseline; record is not a rating.",
        '- **Next Opponent:** '+fixture(e),
        '- **Canonical Sources:** [Sumer offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/), player tables; [nflverse PBP]('+PBP+'), [FTN charting]('+FTN+'); current official staff/depth pages; [NFL injuries](https://www.nfl.com/injuries/) and linked injury news.',
        '- **Provider Data Timestamps:** Sumer team/personnel 2026-10-06 03:51 AM EST (provider label); QB/RB/WR/TE 2026-10-06 04:55 AM ET. Sources retrieved October 6 UTC; exact times and hashes in [source manifest](sources/week5-source-manifest.json). Sharp tables still describe the September 29, Weeks 1–3 sample; NFL injury tables still show Week 4. New injury news has its own publication date below.',
        '- **Reliability & Extraction Flags:** Sumer cumulative EPA and nflverse game EPA are distinct series. Defensive EPA is offense-signed allowed EPA; lower is better. Python ranks use displayed values and competition ties. Provider success differs from the KBA down/distance success definition. Historical pressure/practice data are explicitly dated; absence from a report is not proof of health. Route share remains UNVERIFIED. FTN charting coverage is disclosed. No unavailable value is substituted with zero.',
        '- **Week 5 Verification:** [Definitions, exceptions and checks]('+METHOD+'); [machine-readable evidence](sources/week5-refresh-evidence.json). Previous profiles preserved in [Week 4 archive](archive/week-4/'+slug+'.md).','',
        '### 0. Weekly Matchup & Falsifier Audit (Week 4)','',
        f"- **Previous Matchup Result:** {res['away']} {res['away_score']} at {res['home']} {res['home_score']}; record {e['record']}. [NFL results](https://www.nfl.com/schedules/2026/by-week/week-4). nflverse game: **{g['epa_play']:+.3f} EPA/play**, {g['success']:.2f}% EPA-positive success, **{g['pass_epa']:+.3f} EPA/dropback** ({g['pass_n']} plays), **{g['run_epa']:+.3f} EPA/designed run** ({g['run_n']} plays), {g['turnovers']} turnover play(s). A win/loss does not confirm a mechanism. [Game evidence](sources/week5-refresh-evidence.json).",
        '- **Best Feature Hypothesis:** '+scorecard(e,'best'),'- **Worst Feature Hypothesis:** '+scorecard(e,'worst'),
        '- **Falsifiers Triggered:** '+falsifiers(e),'',
        '### 1. Identity & Scheme Baselines','',
        f'- **Coaching Staff:** {staff}. Rechecked October 6 against the [official staff page]({coach_url}).',
        f"- **Personnel Groupings (Sample: {e['personnel_plays']} charted plays):** "+' | '.join(f"{k}: **{e['personnel'].get(k,'UNVERIFIED')}**" for k in ('11','12','13'))+'. Weeks 1–4, count/rate denominators reconciled. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).',
        f"- **Scheme Rates:** PROE **{e['proe']:+.2f} percentage points** (nflfastR; {e['proe_n']} eligible plays); situation-neutral game-clock tempo **{e['tempo']:.2f} s** ({e['tempo_n']} intervals), Weeks 1–4. Sharp historical motion **{s['offensive-tendencies'][0]}%** and play action **{s['offensive-tendencies'][1]}%** remain Weeks 1–3. [Definitions]({METHOD}); [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/).",
        f"- **Defensive Base & Tendencies:** Nominal front **{front}** (PFR season classification checked October 2; not snap usage). Sharp Weeks 1–3 blitz **{s['defensive-tendencies'][0]}%**, man **{s['coverage'][0]}%**, zone **{s['coverage'][1]}%**. FTN four-man rush **{four['rate']:.2f}%** ({four['n']}/{four['denominator']} usable charted defensive dropbacks; {len(four['games'])}/4 games; {four['excluded']} uncharted/zero-rusher rows excluded). [FTN]({FTN}); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/).",'',
        '### 2. Offensive Profile (Efficiency & Vectors)','',
        '- **Cumulative Team Efficiency:** '+metrics_line(e,'offense')+' [Sumer offense](https://sumersports.com/teams/offensive/).',
        '- **Passing Vector:** '+qb_line(e)+f" Historical Sharp Weeks 1–3 team pressure allowed **{s['offensive-line'][0]}%**, no-blitz pressure allowed **{s['offensive-line'][1]}%**; Week 4 pressure refresh UNVERIFIED.",
        '- **Rushing Vector:** '+ '; '.join(f"{r['name']}: {r['cells'][1]} carries, {signed(r['cells'][2])} EPA/rush, {r['cells'][8]} provider success" for r in e['running_backs'])+f". Cumulative player lines are historical; account for injuries and replacement roles. Sharp Weeks 1–3 stuff allowed **{s['offensive-line'][4]}%**, YBC created **{s['offensive-line'][3]} yd/RB rush**. [Sumer RB](https://sumersports.com/players/running-back/).",
        f"- **Structural Strength:** {strongest.title()} is the stronger current EPA component at {signed(o['epa_'+strongest]['value'])}; an unadjusted four-game comparison, not an established identity.",
        f"- **Structural Vulnerability:** {weakest.title()} is the weaker component at {signed(o['epa_'+weakest]['value'])}. Historical pressure is context; new QB/line health may change this baseline.", '',
        '### 3. Defensive Profile (Efficiency & Funnels)','',
        '- **Cumulative Defensive Allowed:** '+metrics_line(e,'defense')+' [Sumer defense](https://sumersports.com/teams/defensive/).',
        f"- **Pass Defense & Pressure:** Historical Sharp Weeks 1–3 pressure generated **{s['defensive-line'][0]}%**, no-blitz pressure **{s['defensive-line'][1]}%**. Week 4 pressure rate and cumulative four-game sack conversion **UNVERIFIED**; sacks are not a pressure denominator. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).",
        f"- **Run Defense:** Historical Sharp Weeks 1–3 stuff rate **{s['defensive-line'][3]}%**, YBC allowed **{s['defensive-line'][2]} yd/RB rush**. Week 4 trench charting UNVERIFIED.",
        f"- **Defensive Funnel Read:** {'Passing' if float(d['epa_pass']['value'])>float(d['epa_rush']['value']) else 'Rushing' if float(d['epa_rush']['value'])>float(d['epa_pass']['value']) else 'Neither vector'} has the higher allowed EPA in this sample; pass {signed(d['epa_pass']['value'])}, rush {signed(d['epa_rush']['value'])}. Opponent and game-script adjustment remain UNVERIFIED.", '',
        '### 4. Key Personnel, Usage & Trench State','',
        '- **Primary Weapons (Weeks 1–4 cumulative historical usage):** Sumer target share/YPRR retain provider definitions. Twenty-yard explosions are valid completed nflverse receptions of at least 20 yards. Player IDs and receiving totals are reconciled; exceptions remain visible. Route shares lack a compatible all-player routes numerator/denominator and stay UNVERIFIED. [Receiving evidence](sources/week5-refresh-evidence.json).','',
        '| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |',
        '|---|:---:|---:|---:|---:|---:|---|']
    depthnames={normalized_name(name) for r in e['depth'] for name in r[1:]}
    for w in e['weapons']:
        notes=[f"{w['routes']} provider routes" if w['routes'] is not None else 'routes UNVERIFIED']
        notes+=w['issues']
        if normalized_name(w['name']) not in depthnames:notes.append('current depth-chart role UNVERIFIED')
        notes.append('Week 5 availability requires confirmation')
        header.append('| '+' | '.join([w['name'],w['position'],w['target_share'],'UNVERIFIED',w['yprr'],str(w['nflverse']['explosive']) if w['nflverse'] else 'UNVERIFIED','; '.join(notes)])+' |')
    header+=['',f"- **Team Dropback Denominator:** **{e['dropbacks']}** ("+', '.join(f"W{int(r['game_id'].split('_')[1])}: {r['dropbacks']}" for r in e['dropbacks_by_game'])+f"); attempts excluding sack-coded attempts + sacks + scrambles, including spikes. Route-provider eligibility must match. [Definition]({METHOD}).",
        '- **Listed Offensive Line (October 6 depth-chart check):** '+'; '.join(ol)+f'. Team-published unofficial listings, not confirmed Week 5 starters. [Depth chart]({depth_url}).'+(' Houston image still dated September 29; visually rechecked October 6.' if code=='HOU' else ''),
        '- **Quarterback Availability:** '+qb_availability(e),
        '- **Trench & Injury Status (historical Week 4 report re-read October 6):** '+('; '.join(historical_status(r) for r in e['injuries_week4'] if r['position'] in ('G','C','T','OT','OL')) or 'No offensive lineman listed; absence does not establish full health')+'.',
        '- **Defense / Skill / Special Teams Report (historical Week 4):** '+'; '.join(historical_status(r) for r in e['injuries_week4'] if r['position'] not in ('G','C','T','OT','OL'))+'. [NFL report](https://www.nfl.com/injuries/). These practice/game designations do not carry forward to Week 5.']
    header+=news_lines(e)
    header+=['','### 5. Upcoming Matchup Indicators & Falsifiers ('+('Week 5 Bye / Week 6 lookahead' if e['bye'] else 'Week 5')+')','']
    oe=opponent_of(e);opponent=oe['team']
    best,risk,scores=screening(e,oe)
    def compared(kind):return ' / '.join(f"{v} {scores[kind][v]:+.2f}" for v in ('pass','rush'))
    def cutoff(team,vector):
        label,unit,minimum=NEXT_GAME[vector]
        return f"{team}{chr(39) if team.endswith('s') else chr(39)+'s'} nflverse {label} is at or below the Weeks 1–4 league baseline ({baselines[vector]:+.3f}) on at least {minimum} {unit}"
    header+=[f"- **Primary Matchup Advantage (screening candidate):** Relative {best} opportunity {scores['advantage'][best]:+.2f} EPA above compatible baselines: {e['team']} {signed(o['epa_'+best]['value'])} EPA/{best} (32-team mean {LEAGUE['offense'][best]:+.2f}); {opponent} allows {signed(oe['defense']['epa_'+best]['value'])} (mean {LEAGUE['defense'][best]:+.2f}). Compared before selection: {compared('advantage')}. Unadjusted four-game Sumer rates with no football mechanism established: a screening candidate, not an efficiency or betting edge.",
        f"- **Primary Matchup Risk (screening candidate):** {opponent} {risk} opportunity {scores['risk'][risk]:+.2f} EPA above compatible baselines: {opponent} {signed(oe['offense']['epa_'+risk]['value'])} EPA/{risk} (mean {LEAGUE['offense'][risk]:+.2f}); {e['team']} allows {signed(d['epa_'+risk]['value'])} (mean {LEAGUE['defense'][risk]:+.2f}). Compared before selection: {compared('risk')}. Personnel, opponent adjustment and a named mechanism can overturn the pooled comparison.",
        f"- **Active Falsifiers (pre-registered in [{HYPOTHESES.split('/')[-1]}]({HYPOTHESES})):** In the next played game, the {best} lever is contradicted if {cutoff(e['team'],best)}; the {risk} exposure is downgraded if {cutoff(opponent,risk)}. Clearing a cutoff is directional support only; it neither confirms the mechanism nor calibrates a model. Definitions in {METHOD}.",
        '- **Current Availability Adjustment:** Own: '+qb_availability(e)+' Opponent: '+qb_availability(oe)+f' Read both teams’ Section 4 injury follow-up and personnel updates; adjust QB, receiver and trench priors before projection.',
        '- **Uncertainty & Gating Flags:** Four-game rates remain provisional and unadjusted. UNVERIFIED: route shares, flagged YPRR, Week 4 pressure/trench updates, remaining Week 5 practice and final actives, starter confirmation, market/devigged prices and weather. Monday estimates for Tampa Bay/Dallas are recorded where available. FTN coverage is incomplete for Atlanta/New Orleans. Use league priors and wider uncertainty for missing secondary inputs. '+('No Week 5 game or wager applies to this bye; recheck the Week 6 fixture and personnel after the bye.' if e['bye'] else 'Retrieve the executable market and game-day information during the matchup run; an actionable price comes only from track_a_evaluator.evaluate().'),'']
    return '\n'.join(header)

def main():
    ARCHIVE.mkdir(parents=True,exist_ok=True)
    files=[PROFILES/(s+'.md') for s in DATA]+[PROFILES.parent/'README.md']
    for path in files:
        dest=ARCHIVE/path.name
        if not dest.exists():shutil.copy2(path,dest)
    metadata=ARCHIVE/'week4-archive-manifest.json'
    if not metadata.exists():
        metadata.write_text(json.dumps(dict(archived_at=datetime.now(timezone.utc).isoformat(),files=[dict(file=p.name,sha256=hashlib.sha256((ARCHIVE/p.name).read_bytes()).hexdigest()) for p in files]),indent=2),encoding='utf-8')
    instant=datetime.now(timezone.utc)
    now=instant.strftime('%Y-%m-%d %H:%M UTC')+' / '+instant.astimezone(timezone(timedelta(hours=-4))).strftime('%Y-%m-%d %I:%M %p EDT')
    baselines=nflverse_baselines()
    rendered={s:profile(e,now,baselines) for s,e in DATA.items()}
    hypotheses={s:hypothesis_record(e,opponent_of(e),baselines,instant.isoformat()) for s,e in DATA.items()}
    intro=['# NFL Persistent Team Profiles — Week 5 Readiness','',
        f'Updated {instant:%B} {instant.day}, {instant.year} from evidence captured October 6, 2026. All 32 active profiles now use completed regular-season **Weeks 1–4**. The update covers Week 4 results and hypothesis audits, cumulative Sumer efficiency/ranks and personnel, QB/RB/receiving usage, nflverse PROE/neutral tempo/dropbacks, official depth charts and current injury news. **Carolina and Kansas City have Week 5 byes**; their next fixtures are Week 6.',
        '', 'Previous active profiles and the index are preserved in [archive/week-4](2026/archive/week-4/). Profiles follow the [six-section guide](INSTRUCTIONAL-GUIDE.md). [Verification report](2026/sources/WEEK5-VERIFICATION.md), [evidence](2026/sources/week5-refresh-evidence.json), [dated source manifest](2026/sources/week5-source-manifest.json).','',
        'Sumer team/personnel tables were published October 6, 03:51 AM EST (provider label), and player tables 04:55 AM ET. Defensive ranks sort lower allowed EPA first; displayed-value ties share competition ranks. nflverse game-level EPA is a separate series and is identified as a proxy when auditing old Sumer-specific falsifiers.','',
        'Sharp charting remains **Weeks 1–3**, and NFL/team injury tables still describe **Week 4**. Those labels stay visible. NFL injury news adds postgame changes, including Jackson/Mariota at QB and the Eagles’ RB injuries. **Week 5 Monday practice estimates for Tampa Bay/Dallas are added**, along with Tyler Smith’s return window and Joey Porter Jr.’s move to Dallas. Remaining practice reports, starter confirmation and final actives are pending. FTN covers 63/64 games, missing Atlanta–New Orleans; both teams’ four-man rates disclose three-game charting. Route share and unresolved receiving/pressure inputs remain UNVERIFIED.','',
        '| Team | Record through Week 4 | Offensive EPA/play | Defensive EPA/play allowed | Week 5 | Profile |',
        '|---|:---:|:---:|:---:|---|---|']
    for s,e in sorted(DATA.items(),key=lambda x:x[1]['team']):
        fixturedata=e['upcoming'];opp='BYE' if e['bye'] else ('vs. ' if fixturedata['home']==e['team'] else 'at ')+(fixturedata['away'] if fixturedata['home']==e['team'] else fixturedata['home'])
        intro.append(f"| {e['team']} | {e['record']} | {signed(e['offense']['epa_play']['value'])} ({e['offense']['epa_play']['rank']}) | {signed(e['defense']['epa_play']['value'])} ({e['defense']['epa_play']['rank']}) | {opp} | [{s}](2026/{s}.md) |")
    intro+=['','## Data gates','',
        '- Four games do not establish a settled team identity. Outcomes, turnover plays, passing and designed runs are separated in Section 0.',
        '- Injury news and dated reports require personnel adjustments; old OUT designations are not Week 5 designations. Cumulative player rows are historical usage.',
        '- Missing values are not zero. Keep providers, windows and denominator definitions separate; use league priors for unavailable secondary tracking inputs during projections.',
        '- Section 0 reports a directional EPA component separately from the mechanism, which stays Inconclusive without compatible charting. Section 5 levers are screening candidates ranked against 32-team baselines; their falsifiers are pre-registered in [week5-hypotheses.json](2026/sources/week5-hypotheses.json).',
        '- Refresh final practice/designations, executable market prices and matchup weather before pricing, and price only through `track_a_evaluator.evaluate()`. No bets or projections were generated in this maintenance pass. [active-release.json](2026/active-release.json) records the hash of every published file.','']
    publish(rendered,'\n'.join(intro),hypotheses)

def publish(rendered,index_text,hypotheses):
    """Stage, audit and convert the complete set; replace the active files only if all pass."""
    sys.path.insert(0,str(ENGINE))
    from audit_week5_profiles import audit
    from convert_profile import convert
    staging=Path(tempfile.mkdtemp(prefix='.staging-',dir=PROFILES))
    try:
        for s,text in rendered.items():atomic_write_text(staging/f'{s}.md',text)
        atomic_write_text(staging/'index'/'README.md',index_text)
        atomic_write_text(staging/HYPOTHESES,json.dumps(hypotheses,indent=2,ensure_ascii=False))
        result=audit(profiles_dir=staging,index_path=staging/'index'/'README.md',link_roots=(staging,))
        for s in rendered:
            data=convert(staging/f'{s}.md',link_root=PROFILES).model_dump(mode='json')
            atomic_write_text(staging/f'{s}.json',json.dumps(data,indent=2,ensure_ascii=False)+'\n')
        # Every file is staged and checked; now replace the active set.
        for s in rendered:
            for ext in ('.md','.json'):os.replace(staging/f'{s}{ext}',PROFILES/f'{s}{ext}')
        os.replace(staging/'index'/'README.md',PROFILES.parent/'README.md')
        os.replace(staging/HYPOTHESES,PROFILES/HYPOTHESES)
    finally:
        shutil.rmtree(staging,ignore_errors=True)
    published=[PROFILES/f'{s}{ext}' for s in rendered for ext in ('.md','.json')]+[PROFILES.parent/'README.md',PROFILES/HYPOTHESES]
    release=release_manifest(published,dict(generator='apply_week5_refresh.py',
        evidence_sha256=sha256_file(ROOT/'week5-refresh-evidence.json'),
        source_manifest_sha256=sha256_file(ROOT/'week5-source-manifest.json')),base=PROFILES.parent)
    atomic_write_text(PROFILES/'active-release.json',json.dumps(release,indent=2))
    atomic_write_text(ROOT/'week5-audit-result.json',json.dumps(result,indent=2))
    print(f'Published {len(rendered)} audited profiles, their JSON, the index and pre-registered hypotheses; '
          'preserved the Week 4 archive; recorded active-release.json.')
    sys.path.insert(0,str(ENGINE.parent))
    try:
        from freshness_manifest import refresh_repository
        refresh_repository(ENGINE.parent)
    except Exception as exc:  # the release above is complete; only the inventories are pending
        print(f'WARNING: freshness inventories not refreshed ({type(exc).__name__}: {exc}). '
              'Run `python freshness_manifest.py` from the repository root (KBA 12; needs tzdata).')
        raise SystemExit(1)

if __name__=='__main__':main()
