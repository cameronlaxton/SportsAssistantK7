"""Apply audited October 3 enrichments, preserving the original profiles once."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import json
import re
import shutil
from build_oct3_refresh import normalized_name
from fetch_profile_sources_oct3 import DOMAINS
from audit_week3_profiles import OPPONENTS, slug as team_slug

ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'oct3-refresh-evidence.json').read_text(encoding='utf-8'))
BACKUP=ROOT.parent/'archive/week-4/pre-oct3-refresh'
PBP_URL='https://github.com/nflverse/nflverse-data/releases/tag/pbp'
FTN_URL='https://github.com/nflverse/nflverse-data/releases/tag/ftn_charting'
METHOD='sources/OCT3-VERIFICATION.md'
PRACTICE={'Full Participation in Practice':'FP','Limited Participation in Practice':'LP','Did Not Participate In Practice':'DNP','Did Not Participate In Practice':'DNP'}

def status(r):
    return f"{r['position']} {r['name']}: {r['game_status'].upper() if r['game_status'] else 'no game designation listed'} / {PRACTICE.get(r['practice'],r['practice']) or 'practice not listed'}"

def roster_name(name):
    return normalized_name(name.replace('’',"'"))

def injury_for(name,e):
    norm=roster_name(name)
    return next((r for r in e['injuries'] if roster_name(r['name'])==norm),None)

def qb_summary(e):
    row=next((r for r in e['depth_rows'] if r[0]=='QB'),None)
    if not row:return 'QB depth-chart row UNVERIFIED.'
    qb=row[1];i=injury_for(qb,e)
    if i and i['game_status']=='Out':
        backup=next((n for n in row[2:] if n),'UNVERIFIED')
        return f"{qb} is OUT; {backup} is the next listed quarterback, with the actual starter still requiring confirmation. The Weeks 1–3 passing baseline must be adjusted for the replacement."
    return f"First-listed QB: {qb}; " + (status(i)+'.' if i else 'no current NFL report row; depth-chart listing is not confirmation of game-day availability.')

REPAIRS={
 'baltimore-ravens': [('two centers are DNP and Stanley is LP','centers Jovaughn Gwyn and Ethan Pocic are OUT and Ronnie Stanley is QUESTIONABLE')],
 'buffalo-bills': [("Benford's DNP", "Benford's QUESTIONABLE designation")],
 'carolina-panthers': [('Freeling, Lewis, Coker and Legette were DNP Oct 1','Damien Lewis and Xavier Legette are OUT, while Monroe Freeling and Jalen Coker are QUESTIONABLE')],
 'chicago-bears': [('Caleb Williams was DNP','Caleb Williams is OUT')],
 'cincinnati-bengals': [('G Dalton Risner is DNP','G Dalton Risner is QUESTIONABLE after FP')],
 'denver-broncos': [('Zach Allen is LP','Zach Allen returned to FP with no game designation listed')],
 'houston-texans': [("Texans T Trent Brown DNP and G Ed Ingram LP threaten Houston's own passing opportunity", "Texans G Ed Ingram is QUESTIONABLE despite FP; Trent Brown returned to FP with no game designation listed")],
 'indianapolis-colts': [("and the Colts' Grover Stewart DNP may weaken an already poor run front", "but Jayden Daniels is OUT, so that passing rate does not represent the replacement quarterback; Grover Stewart returned to FP with no game designation listed")],
 'jacksonville-jaguars': [('T Cole Van Lanen LP adds protection uncertainty','T Cole Van Lanen returned to FP with no game designation listed')],
 'kansas-city-chiefs': [('Josh Simmons is DNP','Josh Simmons is OUT')],
 'minnesota-vikings': [("Jefferson's DNP", "Justin Jefferson's OUT designation")],
 'new-york-giants': [(' and Burns is out','; the prior Burns absence claim is not revalidated by the current report')],
 'new-york-jets': [('G Dylan Parham DNP','G Dylan Parham OUT')],
 'san-francisco-49ers': [('Trent Williams was DNP, so the top-ranked 49ers passing vector may face a much harder protection test','Trent Williams returned to FP with no game designation listed, so the prior DNP-based concern is superseded while the opponent pressure test remains')],
}

def main():
    BACKUP.mkdir(parents=True,exist_ok=True)
    now=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    for slug,e in DATA.items():
        path=ROOT.parent/(slug+'.md');backup=BACKUP/path.name
        if not backup.exists():shutil.copy2(path,backup)
        text=backup.read_text(encoding='utf-8')
        code=e['code'];domain=DOMAINS[code]
        coach_url=f'https://www.{domain}/team/coaches-roster/' if code!='CHI' else 'https://www.chicagobears.com/team/coaches/'
        depth_url=f'https://www.{domain}/team/depth-chart'
        text=re.sub(r'(?<=\*\*Snapshot:\*\* ).*?(?=Sample Window:)', f'Reverified {now} (EDT = UTC−4). ',text,count=1)
        if 'Reverified '+now not in text:
            text=re.sub(r'^- \*\*Snapshot:\*\* .*$',f'- **Snapshot:** Reverified {now} (Indianapolis EDT = UTC−4).',text,count=1,flags=re.M)
        # Revalidate each named staff member against the role-adjacent official page text.
        staff=re.search(r'HC / OC / DC: (.*?) \(carried',text)[1]
        contexts=' '.join(' '.join(c) for c in e['coach_context']).replace('’',"'")
        for name in staff.split(' / '):
            if code=='TB' and name=='HC Bowles calls defense':continue
            assert name in contexts,(code,name)
        if code=='TB':staff='Todd Bowles / Zac Robinson / no separate DC listed on the current staff page'
        text=re.sub(r'^- \*\*Coaching Staff:.*$',f'- **Coaching Staff:** HC / OC / DC: {staff}. Revalidated Oct 3 against the [official staff page]({coach_url}).',text,flags=re.M)
        scheme=re.search(r'^- \*\*Scheme Rates:.*$',text,re.M)[0]
        replacement=re.sub(r'PROE (?:\*\*)?UNVERIFIED(?:\*\*)?',f"PROE **{e['proe']:+.2f} percentage points** (nflfastR; {e['proe_n']} eligible plays)",scheme,count=1)
        replacement=re.sub(r'Situation-neutral seconds/play (?:\*\*)?UNVERIFIED(?:\*\*)?',f"Situation-neutral seconds/play **{e['neutral_game_clock_seconds']:.2f} s** (custom game-clock filter; {e['pace_n']} intervals)",replacement,count=1)
        replacement+=f' [Definitions and play-level evidence]({METHOD}).'
        text=text.replace(scheme,replacement)
        line=re.search(r'^- \*\*Defensive Base & Tendencies:.*$',text,re.M)[0]
        four=e['ftn_four_man']
        value=f"Four-man rush **{four['rate']:.2f}%** (FTN: {four['n']}/{four['denominator']} charted defensive dropbacks; {four['defensive_dropbacks']-four['denominator']} uncharted/zero-rusher rows excluded)"
        if 'Four-man rush' in line:
            fresh=re.sub(r'Four-man rush (?:\*\*)?UNVERIFIED(?:\*\*)?(?: \(Sharp three-game\))?',value,line)
        else:fresh=line+' | '+value+'.'
        fresh+=f' [FTN Data via nflverse]({FTN_URL}); separate from Sharp charting.'
        text=text.replace(line,fresh)
        # Historical source paragraph is superseded, not silently represented as current.
        text=re.sub(r'NFL Week 4 practice report read 2026-10-01; Sunday final designations pending\.', 'NFL Week 4 report re-read Oct 3; published game designations are recorded below. Monday designations may still change.',text)
        text=re.sub(r'NFL Week 4 practice statuses[^.]*\.', 'NFL Week 4 report re-read Oct 3; see Section 4 for current practice and game designations.',text)
        timestamp_note=f"\n- **October 3 Verification:** PROE, neutral game-clock tempo, receiving explosions and team dropback counts calculated from a fresh nflverse download; four-man rush from FTN Data via nflverse; current staff, depth charts and NFL report saved locally. [Method, source limitations and checks]({METHOD})."
        at=text.index('\n### 0.')
        text=text[:at].rstrip()+timestamp_note+'\n'+text[at:]
        # Correct stale claims that all explosive receiving counts are unknown.
        text=text.replace('or current 20+ reception count','; current 20+ counts are now reconciled from PFR and nflverse')
        text=text.replace('and 20+ reception counts remain UNVERIFIED','remain UNVERIFIED; 20+ receptions are now reconciled')
        text=text.replace('Route share, 20+ reception counts, PROE and true situation-neutral seconds/play remain UNVERIFIED.', 'Route share remains UNVERIFIED; 20+ receiving counts, PROE and explicitly defined neutral game-clock tempo were verified Oct 3.')
        text=text.replace('Route share and 20+ receiving counts are **UNVERIFIED** because a current same-window source is unavailable.', 'Route share remains **UNVERIFIED** because the current public feeds lack an all-player routes numerator; 20+ receiving counts were reconciled Oct 3.')
        text=text.replace('Route share and individual 20+ receptions are not published in the free tables.', 'Route share is not supplied by the current free feeds; individual 20+ catches are now reconciled from PFR and nflverse.')
        text=text.replace('all Week 4 injury statuses are as of Oct 1, not final Sunday designations.', 'Week 4 practice and game designations were refreshed Oct 3; game-day actives are still separate.')
        text=text.replace('comparable route share ;', 'comparable route share;')
        text=text.replace('NFL practice report Wednesday Sep 30 (as captured Oct 1)', 'NFL practice/game report refreshed Oct 3 (supersedes the Sep 30 report)')
        text=text.replace('NFL practice report captured Oct 1, 2026', 'NFL practice/game report refreshed Oct 3, 2026')
        text=text.replace('NFL practice report retrieved Oct 1, 2026', 'NFL practice/game report refreshed Oct 3, 2026')
        # Build the weapon table from preserved provider rows and reconciled reception counts.
        lines=text.splitlines();out=[]
        by_name={w['previous_name']:w for w in e['weapons']}
        for line in lines:
            if line.startswith('- **Primary Weapons'):
                out.append('- **Primary Weapons (Weeks 1–3 historical usage):** Target share, routes and YPRR retain their labeled provider definitions. Explosive counts are completed receptions of at least 20 yards, cross-checked between PFR and nflverse. Route share remains **UNVERIFIED**: no current all-player routes numerator is supplied by the public FTN feed. Historical usage is not a Week 4 availability claim. [Receiving audit](sources/oct3-refresh-evidence.json).')
                continue
            if line.startswith('| ') and not line.startswith('| Player'):
                cells=[c.strip() for c in line.strip('|').split('|')]
                if len(cells)==7:
                    name=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',cells[0])
                    if name=='Darren Waller' and code=='MIA':continue
                    w=by_name[name];assert w['verified_explosive'] is not None,(slug,name)
                    cells[0]=w['name'];cells[5]=str(w['verified_explosive'])
                    note=cells[6]
                    for old in ['Oct 1 DNP; ','LP Wednesday; ']:note=note.replace(old,'')
                    if code=='BAL' and name=='Zay Flowers':
                        cells[4]='UNVERIFIED';note='Published 25 routes / 234 yards implies 9.36 YPRR; exposure anomaly unresolved, so YPRR is excluded from matchup inputs'
                    if code=='SF' and name=='Deebo Samuel':
                        cells[4]='UNVERIFIED';note='Published 61 routes / 2.61 YPRR implies about 159 yards, conflicting with 79 PFR/nflverse yards; routes/YPRR exposure unresolved'
                    if code=='BUF' and name=='Khalil Shakir':note+='; PFR 94 vs nflverse 84 receiving yards (known Week 1 conflict); both confirm zero 20+ catches'
                    ir=injury_for(w['name'],e)
                    if ir:note+='; Oct 3: '+status(ir)
                    depthnames=[roster_name(n) for r in e['depth_all'] for n in r[1:] if n]
                    if roster_name(w['name']) not in depthnames:
                        note+='; absent from captured depth chart or name not reconciled: current role UNVERIFIED'
                    cells[6]=note
                    line='| '+' | '.join(cells)+' |'
            out.append(line)
        text='\n'.join(out)+'\n'
        # Replace old injury blocks with all current listed rows and positional starters.
        start=text.index('### 4.');end=text.index('### 5.')
        section=text[start:end]
        table_end=section.rfind('\n|')
        table_end=section.index('\n',table_end+1)
        section=section[:table_end]+'\n\n'
        if e.get('quarantined_weapon'):
            section+='- **Removed incompatible provider row:** Darren Waller’s published Sumer row has no matching Weeks 1–3 Miami receiving record and is absent from the current depth chart; excluded from active usage inputs. Greg Dulcich remains the listed TE with 9 receptions, 90 yards and one 20+ catch. Original row preserved in the October 3 archive.\n'
        db=', '.join(f"W{r['game_id'].split('_')[1].lstrip('0')}: {r['dropbacks']}" for r in e['dropbacks_by_game'])
        section+=f"- **Team Dropback Denominator:** **{e['dropbacks']}** ({db}); pass attempts excluding sack-coded attempts + sacks + scrambles, valid regular-season plays, including spikes. Raw `pass == 1` counts and spike totals are saved separately; route-share denominators must match the route provider's eligibility rules. [Reconciliation]({METHOD}).\n"
        ol=[]
        for pos in ('LT','LG','C','RG','RT'):
            row=next(r for r in e['depth_rows'] if r[0]==pos);name=row[1];ir=injury_for(name,e)
            if not name:
                ol.append(f"{pos} UNVERIFIED (first slot blank; {row[2]} listed second)")
                continue
            note=(f"{ir['game_status'].upper() or 'no game designation'} / {PRACTICE.get(ir['practice'],ir['practice']) or 'practice unlisted'}" if ir else 'not listed on current NFL report')
            ol.append(f'{pos} {name} ({note})')
        section+='- **Listed Offensive Line (Oct 3 depth-chart check):** '+'; '.join(ol)+f'. These are team-published depth-chart listings, not a confirmed starting five. [Team depth chart]({depth_url}).\n'
        section+='- **Quarterback Availability:** '+qb_summary(e)+f' [Depth chart]({depth_url}); [NFL report](https://www.nfl.com/injuries/).\n'
        olrows=[r for r in e['injuries'] if r['position'] in ('G','C','T','OT','OL')]
        other=[r for r in e['injuries'] if r not in olrows]
        section+='- **Trench & Injury Status (NFL report captured Oct 3):** '+('; '.join(status(r) for r in olrows) or 'No offensive lineman listed; absence from the report does not establish full health')+'.\n'
        section+='- **Defense / Skill / Special Teams Report:** '+('; '.join(status(r) for r in other) or 'No rows captured')+'. [Official NFL report](https://www.nfl.com/injuries/). FP/LP/DNP describe practice only; a blank game-status field is not a confirmed active designation.\n\n'
        text=text[:start]+section+text[end:]
        for old,new in REPAIRS.get(slug,[]):text=text.replace(old,new)
        opponent=DATA[team_slug(OPPONENTS[e['team']])]
        flags='Three-game rates remain provisional and not opponent adjusted. UNVERIFIED: player route shares and any explicitly flagged routes/YPRR, exact provider-specific Week 3 falsifier inputs, final game-day actives, replacement QB confirmation where needed, current market/devigged prices and weather. FTN four-man rates use only charted rows; custom neutral game-clock tempo is not Sharp play-clock usage. Apply league priors and wider uncertainty to unavailable secondary inputs.'
        text=re.sub(r'^- \*\*Uncertainty & Gating Flags:.*$',f'- **Uncertainty & Gating Flags:** {flags}',text,flags=re.M)
        availability='Own QB: '+qb_summary(e)+' Opponent QB: '+qb_summary(opponent)
        key_out=[r['name']+' ('+r['position']+')' for r in e['injuries'] if r['game_status']=='Out' and r['position'] in ('WR','TE','RB')]
        opp_out=[r['name']+' ('+r['position']+')' for r in opponent['injuries'] if r['game_status']=='Out' and r['position'] in ('WR','TE','RB')]
        if key_out:availability+=' Own skill players OUT: '+', '.join(key_out)+'.'
        if opp_out:availability+=' Opponent skill players OUT: '+', '.join(opp_out)+'.'
        insert=text.index('- **Uncertainty & Gating Flags:')
        text=text[:insert]+'- **Current Availability Adjustment (Oct 3):** '+availability+' Historical efficiency levers require these personnel adjustments before projection.\n'+text[insert:]
        if code in ('CLE','PIT'):
            text=text.replace('- **Next Opponent:**','- **Next Opponent:** Historical Week 4 fixture, already completed Oct 1; retained for baseline audit. ',1)
            marker='- **October 3 Game-State Note:** Week 4 Pittsburgh at Cleveland has finished (Cleveland 24, Pittsburgh 20); current records are CLE 3–1 and PIT 2–2. Sections 0–3 intentionally retain the common Weeks 1–3 baseline; Section 5 is a historical hypothesis, not an upcoming wager. [nflverse Week 4 result](https://github.com/nflverse/nflverse-data/releases/tag/pbp).\n'
            # Score is checked against raw PBP below before any writes.
            import csv
            game=[r for r in csv.DictReader((ROOT/'nflverse-pbp-2026-10-03.csv').open()) if r['game_id']=='2026_04_PIT_CLE']
            assert game
            hs,aws=int(game[-1]['home_score']),int(game[-1]['away_score'])
            marker=marker.replace('Cleveland 24, Pittsburgh 20',f'Cleveland {hs}, Pittsburgh {aws}')
            text=text.replace('### 0.',marker+'\n### 0.',1)
        path.write_text(text,encoding='utf-8')
    print('Updated 32 active profiles; preserved pre-refresh copies in',BACKUP)

if __name__=='__main__':main()
