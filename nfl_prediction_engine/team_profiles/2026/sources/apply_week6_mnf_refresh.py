"""Apply the scoped Week 6 Monday-night refresh (San Francisco and Washington only).

Order: verify the two active profiles against active-release.json, archive them once to
archive/week-5/ (hash manifest), render both profiles from week6-mnf-refresh-evidence.json,
pre-register the Week 6 levers in week6-mnf-hypotheses.json, convert and validate the JSON
in a staging directory, and only then replace the four active files. active-release.json
keeps the Week 5 release for the other 30 teams and records the replaced hashes plus a
`supplements` entry naming this generator, its evidence and its source manifest.

Scoring rules are unchanged from apply_week5_refresh.py: Section 0 reports the selected
directional component separately from the mechanism (Inconclusive without compatible
charting); Section 5 levers are screening candidates against 32-team Sumer baselines.
"""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from pathlib import Path
from statistics import mean
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

from build_pfr_week1_2 import normalized_name
from capture_lib import atomic_write_text, sha256_file, load_json

ROOT = Path(__file__).resolve().parent
PROFILES = ROOT.parent
ENGINE = PROFILES.parent.parent
ARCHIVE = PROFILES / 'archive/week-5'
DATA = load_json(ROOT / 'week6-mnf-refresh-evidence.json')
META = DATA.pop('_meta')
MANIFEST = {r['key']: r for r in load_json(ROOT / 'week6-mnf-source-manifest.json')}
METHOD = 'sources/WEEK6-MNF-VERIFICATION.md'
HYPOTHESES = 'sources/week6-mnf-hypotheses.json'
EVIDENCE = 'sources/week6-mnf-refresh-evidence.json'
NEXT_GAME = {'pass': ('EPA/dropback', 'dropbacks', 20), 'rush': ('EPA/designed run', 'designed runs', 15)}
PBP = 'https://github.com/nflverse/nflverse-data/releases/tag/pbp'
FTN = 'https://github.com/nflverse/nflverse-data/releases/tag/ftn_charting'
PRACTICE = {'FP': 'FP', 'LP': 'LP', 'DNP': 'DNP', '': '—'}
LEAGUE = next(iter(DATA.values()))['league_sumer_means']
BASE = {'pass': META['league_nflverse_all_completed']['pass_epa'], 'rush': META['league_nflverse_all_completed']['run_epa'],
        'pass_n': META['league_nflverse_all_completed']['pass_n'], 'rush_n': META['league_nflverse_all_completed']['run_n']}
OPP_NAME = {'SEA': 'Seattle Seahawks', 'NYG': 'New York Giants'}

# Dated personnel news (official reports first; secondary reports labeled as such).
NEWS = {
    'SF': [
        ('2026-10-18', 'Mike Evans (ribs, Achilles) did not practice Thursday–Saturday and is QUESTIONABLE; a secondary report calls him a game-time decision. His Week 1–5 usage is the largest single receiving share on the team, so his status is a critical input for SF passing props and a material input for the side.',
         'https://www.fantasypros.com/nfl/news/614437/mike-evans-ribsachilles-listed-questionable-monday.php'),
        ('2026-10-17', 'Deebo Samuel Sr. (hamstring), Nick Bosa (knee, calf), Marques Sigle (ankle) and Garret Wallow (hamstring) are OUT. Christian Kirk (calf, LP all week), Gracen Halton (DNP all week), Upton Stout, Mykel Williams and Siran Neal are QUESTIONABLE. Christian McCaffrey and Trent Williams had Thursday rest days and full practices Friday/Saturday with no designation.',
         MANIFEST['official-sf-injuries']['url']),
    ],
    'WAS': [
        ('2026-10-17', 'Jacory Croskey-Merritt (groin; team rushing leader) is OUT; Rachaad White and Austin Ekeler are expected to share the work, and the team will decide Monday whether to activate Jeremy McNichols (QUESTIONABLE, full practice all week). Marcus Mariota, Charles Omenihu and Javontae Jean-Baptiste are also OUT.',
         MANIFEST['official-was-week6-status']['url']),
        ('2026-10-17', 'Jayden Daniels (left elbow) practiced fully all week with no game designation; he started Week 5 after missing Weeks 3–4. Stefon Diggs (hamstring; DNP/LP/LP) is QUESTIONABLE; Terry McLaurin (hamstring/rest; LP/DNP/LP) has no game designation.',
         MANIFEST['official-was-injuries']['url']),
    ],
}


def signed(x):
    return f'{float(x):+.2f}'


def depth_names(e):
    out = {}
    for row in e['depth']:
        for name in row[1:]:
            parts = name.replace(' Sr.', '').replace(' Jr.', '').split()
            key = normalized_name(parts[0][0] + '.' + ' '.join(parts[1:])) if len(parts) > 1 else normalized_name(name)
            out.setdefault(key, (name, row[0]))
    for r in e['injuries_week6']:
        parts = r['name'].replace(' Sr.', '').replace(' Jr.', '').split()
        key = normalized_name(parts[0][0] + '.' + ' '.join(parts[1:]))
        out.setdefault(key, (r['name'], r['position']))
    return out


def full_name(e, pbp):
    return depth_names(e).get(normalized_name(pbp.replace(' Sr.', '').replace(' Jr.', '')), (None, None))


def injury_for(e, name):
    return next((r for r in e['injuries_week6'] if normalized_name(r['name']) == normalized_name(name)), None)


def designation(r):
    status = r['game_status'] if r['game_status'] and r['game_status'] != 'UNSPECIFIED' else 'no game designation'
    return f"{status} ({'/'.join(PRACTICE.get(x, x) for x in (r['thu'], r['fri'], r['sat']))} Thu/Fri/Sat)"


def prior_audit(e):
    """Section 0 against the levers pre-registered in week5-hypotheses.json."""
    h = e['prior_hypotheses']
    own, opp = e['prev_game'], e['opponent_prev_game']
    def score(lever, side_rates, who):
        vector = lever['vector']
        val = side_rates['pass_epa' if vector == 'pass' else 'run_epa']
        n = side_rates['pass_n' if vector == 'pass' else 'run_n']
        label = NEXT_GAME[vector][0]
        cut, minimum = lever['threshold'], lever['minimum_sample']
        if n < minimum:
            return 'insufficient sample', 'Inconclusive (sample below minimum)', val, n, label, cut, minimum
        triggered = val <= cut
        if lever['kind'] == 'advantage':
            comp = 'contradicted' if triggered else 'supported'
        else:
            comp = 'not realized (downgraded)' if triggered else 'realized'
        return comp, 'Triggered' if triggered else 'Not triggered', val, n, label, cut, minimum
    adv = score(h['advantage'], own, 'own')
    risk = score(h['risk'], opp, 'opp')
    opp_name = OPP_NAME[e['prev_opponent']]
    best = (f"Directional component **{adv[0]}**; mechanism **Inconclusive**. Prior (registered {h['registered_at'][:10]}): "
            f"{h['advantage']['vector']} advantage for {h['advantage']['offense']} against {h['advantage']['defense']} "
            f"(screening score {h['advantage']['screening_scores'][h['advantage']['vector']]:+.2f}). Observed: own nflverse "
            f"{adv[4]} {adv[2]:+.3f} on {adv[3]} plays versus the registered cutoff {adv[5]:+.4f} (minimum {adv[6]}). "
            'One game\'s sign tests the directional component only; it neither confirms nor falsifies the mechanism.')
    worst = (f"Directional component **{risk[0]}**; mechanism **Inconclusive**. Prior: {h['risk']['offense']} "
             f"{h['risk']['vector']} exposure against {h['risk']['defense']} (screening score "
             f"{h['risk']['screening_scores'][h['risk']['vector']]:+.2f}). Observed: {opp_name} nflverse {risk[4]} "
             f"{risk[2]:+.3f} on {risk[3]} plays versus the registered cutoff {risk[5]:+.4f} (minimum {risk[6]}).")
    fals = (f"Advantage cutoff: **{adv[1]}**; {adv[4]} {adv[2]:+.3f}, {adv[3]} plays, contradicted at ≤{adv[5]:+.4f}, "
            f"minimum {adv[6]}. Risk cutoff: **{risk[1]}**; {opp_name} {risk[4]} {risk[2]:+.3f}, {risk[3]} plays, "
            f"downgraded at ≤{risk[5]:+.4f}, minimum {risk[6]}. Registered in [week5-hypotheses.json](sources/week5-hypotheses.json). "
            'A triggered cutoff contradicts only its directional component; one that does not trigger confirms nothing.')
    return best, worst, fals, dict(advantage=adv[:4], risk=risk[:4])


def opportunity(off_team, def_team, v):
    return (float(off_team['offense']['epa_' + v]['value']) - LEAGUE['offense'][v]) + \
           (float(def_team['defense']['epa_' + v]['value']) - LEAGUE['defense'][v])


def screening(e, oe):
    scores = {'advantage': {v: opportunity(e, oe, v) for v in ('pass', 'rush')},
              'risk': {v: opportunity(oe, e, v) for v in ('pass', 'rush')}}
    return max(scores['advantage'], key=scores['advantage'].get), max(scores['risk'], key=scores['risk'].get), scores


def hypothesis_record(e, oe, now):
    best, risk, scores = screening(e, oe)
    g = e['upcoming']
    def lever(kind, vector, offense, defense):
        label, unit, minimum = NEXT_GAME[vector]
        return {'kind': kind, 'vector': vector, 'offense': offense['team'], 'defense': defense['team'],
                'status': 'screening candidate; football mechanism not established',
                'screening_scores': scores[kind], 'sumer_league_baselines': {'offense': LEAGUE['offense'][vector], 'defense_allowed': LEAGUE['defense'][vector]},
                'observable': f"{offense['team']} nflverse {label} in the next played game",
                'definition': 'nflverse EPA definitions in ' + METHOD,
                'contradicted_if': f"at or below {BASE[vector]:+.4f} (nflverse 2026 play-weighted league mean, all completed games in the capture, {BASE[vector + '_n']} plays)",
                'threshold': BASE[vector], 'minimum_sample': minimum, 'sample_unit': unit,
                'note': 'Clearing the threshold is directional support only; it neither confirms the mechanism nor calibrates a model.'}
    return {'team': e['team'], 'code': e['code'], 'registered_at': now, 'game': {k: g[k] for k in ('id', 'home', 'away', 'time_utc')},
            'advantage': lever('advantage', best, e, oe), 'risk': lever('risk', risk, oe, e)}


def qb_line(e):
    rows = []
    for q in e['quarterbacks']:
        if q['dropbacks'] < 5:
            continue
        name = full_name(e, q['pbp_name'])[0] or q['pbp_name']
        rows.append(f"{name}: **{q['epa_per_qb_play']:+.2f} EPA/QB play** (nflverse), {q['qb_plays']} QB plays, "
                    f"{q['dropbacks']} dropbacks at {q['epa_per_dropback']:+.3f} EPA/dropback, completion {q['completion']:.2f}%, "
                    f"aDOT {q['adot']:.2f} yd, TTT UNVERIFIED, scramble {q['scramble_rate']:.2f}%, {len(q['games'])} game(s)")
    return '; '.join(rows) + '. Listed by dropbacks; nflverse QB plays = dropbacks (incl. sacks/scrambles) + designed QB runs. Sumer player rows were not server-rendered in the October 19 capture and are not used.'


def weapons_table(e):
    lines = ['| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |',
             '|---|:---:|---:|---:|---:|---:|---|']
    picked = [x for x in e['usage']['receivers'] if x['targets'] >= 10][:6]
    for x in picked:
        name, pos = full_name(e, x['pbp_name'])
        name = name or x['pbp_name']
        inj = injury_for(e, name)
        note = [f"{x['targets']} targets, {x['receptions']} rec, {int(x['yards'])} yd in {x['games']} games; air-yard share {x['air_share']:.1f}%"]
        note.append('Week 6: ' + designation(inj) if inj else 'Week 6: not on the official report')
        lines.append('| ' + ' | '.join([name, pos or 'UNVERIFIED', f"{x['target_share']:.2f}%", 'UNVERIFIED', 'UNVERIFIED', str(x['explosive']), '; '.join(note)]) + ' |')
    return lines


def rush_line(e):
    out = []
    for x in e['usage']['rushers'][:3]:
        name = full_name(e, x['pbp_name'])[0] or x['pbp_name']
        out.append(f"{name}: {x['carries']} carries, {int(x['yards'])} yd, {x['epa_per_carry']:+.2f} EPA/carry, {x['success_rate']:.2f}% EPA-positive ({x['games']} games)")
    return '; '.join(out)


def profile(e, oe, now):
    slug = e['team'].lower().replace(' ', '-')
    code = e['code']
    old = (ARCHIVE / f'{slug}.md').read_text(encoding='utf-8')
    staff = re.search(r'^- \*\*Coaching Staff:\*\* (.*?)\. Rechecked', old, re.M)[1]
    front = re.search(r'Nominal front \*\*(.*?)\*\*', old)[1]
    o, d, s, four = e['offense'], e['defense'], e['sharp'], e['four_man']
    g, res = e['prev_game'], e['prev_result']
    best_txt, worst_txt, fals_txt, _ = prior_audit(e)
    strongest = max(('pass', 'rush'), key=lambda v: float(o['epa_' + v]['value']))
    weakest = min(('pass', 'rush'), key=lambda v: float(o['epa_' + v]['value']))
    up = e['upcoming']
    opp = oe['team']
    home = up['home'] == e['team']
    venue = up['venue']
    names = {'SF': 'San Francisco 49ers', 'WAS': 'Washington Commanders', 'SEA': 'Seattle Seahawks', 'NYG': 'New York Giants'}
    ol = []
    for pos in ('LT', 'LG', 'C', 'RG', 'RT'):
        row = next((r for r in e['depth'] if r[0] == pos), None)
        name = row[1] if row and len(row) > 1 else 'UNVERIFIED'
        inj = injury_for(e, name)
        ol.append(f"{pos} {name} ({'Week 6 ' + designation(inj) if inj else 'not on the Week 6 report'})")
    qb_depth = next((r for r in e['depth'] if r[0] == 'QB'), ['QB', 'UNVERIFIED'])
    qb_inj = injury_for(e, qb_depth[1])
    qb_avail = (f"{qb_depth[1]} is listed first on the official depth chart; Week 6 report: "
                f"{designation(qb_inj) if qb_inj else 'not listed'}. Game-day inactive list UNVERIFIED until it is released about 90 minutes before kickoff.")
    trench = [designation_line(r) for r in e['injuries_week6'] if r['position'] in ('T', 'G', 'C', 'OT', 'OL')]
    others = [designation_line(r) for r in e['injuries_week6'] if r['position'] not in ('T', 'G', 'C', 'OT', 'OL')]
    best, risk, scores = screening(e, oe)
    compared = lambda kind: ' / '.join(f"{v} {scores[kind][v]:+.2f}" for v in ('pass', 'rush'))
    def cutoff(team, vector):
        label, unit, minimum = NEXT_GAME[vector]
        return f"{team}{chr(39) if team.endswith('s') else chr(39) + 's'} nflverse {label} is at or below the 2026 league baseline ({BASE[vector]:+.3f}) on at least {minimum} {unit}"
    pers = e['personnel']
    pers_line = ' | '.join(f"{k}: **{pers.get(k, 'UNVERIFIED')}**" for k in ('11', '12', '13'))
    if code == 'SF' and '21' in pers:
        pers_line += f" | 21: **{pers['21']}**"
    lines = [f"## {e['team']} — Tactical & Metric Profile", '',
        f"- **Snapshot:** Updated {now} (Indianapolis EDT = UTC−4). Sample Window: 2026 Regular Season Weeks 1–5 (Record: {e['record']}). Five games remain a provisional, noise-dominated baseline; record is not a rating.",
        f"- **Next Opponent:** Week 6 {'vs.' if home else 'at'} {opp}; {up['local_date']}, {up['local_time']} ET; {venue['name']}, {venue['city']}, {venue['country']}. Monday Night Football. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/week-6).",
        '- **Canonical Sources:** [Sumer offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [personnel](https://sumersports.com/teams/offensive/personnel-tendency/); [nflverse PBP](' + PBP + '), [FTN charting](' + FTN + '); official staff, depth-chart and Week 6 injury-report pages; [Sharp tables](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/).',
        f"- **Provider Data Timestamps:** Sumer team/personnel {META['sumer_team_label']} (provider label); nflverse PBP and FTN captured 2026-10-19 UTC (complete through Week 6 Sunday; this profile's window stops at Week 5 because both teams play Week 6 on Monday). Sharp tables captured 2026-10-19; the page states no sample window (UNVERIFIED). Official Week 6 injury reports (Thu/Fri/Sat) retrieved 2026-10-19. Exact times and hashes in [source manifest](sources/week6-mnf-source-manifest.json).",
        '- **Reliability & Extraction Flags:** Sumer cumulative EPA and nflverse game EPA are distinct series; defensive EPA is offense-signed allowed EPA (lower is better). Ranks use displayed values with competition ties. Sumer player pages no longer render rows server-side, so QB, rushing and receiving usage come from nflverse play-by-play; route share and YPRR are UNVERIFIED. Sharp window UNVERIFIED. Absence from an injury report is not proof of health. No unavailable value is substituted with zero.',
        f"- **Week 6 MNF Verification:** [Definitions, exceptions and checks]({METHOD}); [machine-readable evidence]({EVIDENCE}). Previous profile preserved in [Week 5 archive](archive/week-5/{slug}.md).", '',
        '### 0. Weekly Matchup & Falsifier Audit (Week 5)', '',
        f"- **Previous Matchup Result:** {names[res['away']]} {res['away_score']} at {names[res['home']]} {res['home_score']}; record {e['record']}. [NFL results](https://www.nfl.com/schedules/2026/by-week/week-5). nflverse game: **{g['epa_play']:+.3f} EPA/play**, {g['success']:.2f}% EPA-positive success, **{g['pass_epa']:+.3f} EPA/dropback** ({g['pass_n']} plays), **{g['run_epa']:+.3f} EPA/designed run** ({g['run_n']} plays), {g['turnovers']} turnover play(s). A win/loss does not confirm a mechanism. [Game evidence]({EVIDENCE}).",
        '- **Best Feature Hypothesis:** ' + best_txt,
        '- **Worst Feature Hypothesis:** ' + worst_txt,
        '- **Falsifiers Triggered:** ' + fals_txt, '',
        '### 1. Identity & Scheme Baselines', '',
        f"- **Coaching Staff:** {staff}. Rechecked October 19 against the [official staff page]({MANIFEST['official-' + code.lower() + '-coaches']['url']}).",
        f"- **Personnel Groupings (Sample: {e['personnel_plays']} charted plays):** {pers_line}. Weeks 1–5, count/rate denominators reconciled. [Sumer personnel](https://sumersports.com/teams/offensive/personnel-tendency/).",
        f"- **Scheme Rates:** PROE **{e['proe']:+.2f} percentage points** (nflfastR; {e['proe_n']} eligible plays); situation-neutral game-clock tempo **{e['tempo']:.2f} s** ({e['tempo_n']} intervals), Weeks 1–5. Sharp motion **{s['offensive-tendencies'][0]}%**, play action **{s['offensive-tendencies'][1]}%**, shotgun **{s['offensive-tendencies'][3]}%** (Sharp window UNVERIFIED). [Definitions]({METHOD}); [Sharp tendencies](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/).",
        f"- **Defensive Base & Tendencies:** Nominal front **{front}** (PFR season classification checked October 2; not snap usage). Sharp blitz **{s['defensive-tendencies'][0]}%**, man **{s['coverage'][0]}%**, zone **{s['coverage'][1]}%**, middle-closed **{s['coverage'][2]}%** (window UNVERIFIED). FTN four-man rush **{four['rate']:.2f}%** ({four['n']}/{four['denominator']} usable charted defensive dropbacks; {len(four['games'])}/5 games; {four['excluded']} uncharted/zero-rusher rows excluded). [FTN]({FTN}); [coverage](https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/).", '',
        '### 2. Offensive Profile (Efficiency & Vectors)', '',
        '- **Cumulative Team Efficiency:** ' + metrics_line(e, 'offense') + ' [Sumer offense](https://sumersports.com/teams/offensive/).',
        '- **Passing Vector:** ' + qb_line(e) + f" Sharp team pressure allowed **{s['offensive-line'][0]}%**, no-blitz pressure allowed **{s['offensive-line'][1]}%**, time to throw **{s['offensive-line'][2]} s** (window UNVERIFIED).",
        '- **Rushing Vector:** ' + rush_line(e) + f". nflverse Weeks 1–5. Sharp stuff allowed **{s['offensive-line'][4]}%**, YBC created **{s['offensive-line'][3]} yd/RB rush** (window UNVERIFIED).",
        f"- **Structural Strength:** {strongest.title()} is the stronger current EPA component at {signed(o['epa_' + strongest]['value'])}; an unadjusted five-game comparison, not an established identity.",
        f"- **Structural Vulnerability:** {weakest.title()} is the weaker component at {signed(o['epa_' + weakest]['value'])}. Week 6 availability (Section 4) can change this baseline.", '',
        '### 3. Defensive Profile (Efficiency & Funnels)', '',
        '- **Cumulative Defensive Allowed:** ' + metrics_line(e, 'defense') + ' [Sumer defense](https://sumersports.com/teams/defensive/).',
        f"- **Pass Defense & Pressure:** Sharp pressure generated **{s['defensive-line'][0]}%**, no-blitz pressure **{s['defensive-line'][1]}%** (window UNVERIFIED). Sack conversion **UNVERIFIED**; sacks are not a pressure denominator. [Sharp DL](https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/).",
        f"- **Run Defense:** Sharp stuff rate **{s['defensive-line'][3]}%**, YBC allowed **{s['defensive-line'][2]} yd/RB rush** (window UNVERIFIED).",
        f"- **Defensive Funnel Read:** {'Passing' if float(d['epa_pass']['value']) > float(d['epa_rush']['value']) else 'Rushing'} has the higher allowed EPA in this sample; pass {signed(d['epa_pass']['value'])}, rush {signed(d['epa_rush']['value'])}. Opponent and game-script adjustment remain UNVERIFIED in this table; the opponent-adjusted team ratings are in ratings/ratings-2026-before-week6.json.", '',
        '### 4. Key Personnel, Usage & Trench State', '',
        f"- **Primary Weapons (Weeks 1–5 cumulative, nflverse):** Target share = player targets / team targets ({e['usage']['team_targets']}) on statistical pass plays; twenty-yard explosions are completed receptions of at least 20 yards. Route share and YPRR need an all-player routes source and stay UNVERIFIED. [Receiving evidence]({EVIDENCE}).", '']
    lines += weapons_table(e)
    lines += ['',
        f"- **Team Dropback Denominator:** **{e['dropbacks']}** (" + ', '.join(f"W{int(r['game_id'].split('_')[1])}: {r['dropbacks']}" for r in e['dropbacks_by_game']) + f"); attempts excluding sack-coded attempts + sacks + scrambles, including spikes. [Definition]({METHOD}).",
        '- **Listed Offensive Line (October 19 depth-chart check):** ' + '; '.join(ol) + f". Team-published unofficial listing, not confirmed starters. [Depth chart]({MANIFEST['official-' + code.lower() + '-depth']['url']}).",
        '- **Quarterback Availability:** ' + qb_avail,
        '- **Trench & Injury Status (official Week 6 report, final Saturday designations):** ' + ('; '.join(trench) if trench else 'No offensive lineman listed; absence does not establish full health') + '.',
        '- **Defense / Skill / Special Teams Report (official Week 6):** ' + '; '.join(others) + f". [Official report]({MANIFEST['official-' + code.lower() + '-injuries']['url']}).",
    ]
    for date, msg, url in NEWS[code]:
        lines.append(f'- **Personnel Update ({date} ET):** {msg} [Source]({url}).')
    lines += ['', '### 5. Upcoming Matchup Indicators & Falsifiers (Week 6)', '',
        f"- **Primary Matchup Advantage (screening candidate):** Relative {best} opportunity {scores['advantage'][best]:+.2f} EPA above compatible baselines: {e['team']} {signed(o['epa_' + best]['value'])} EPA/{best} (32-team mean {LEAGUE['offense'][best]:+.2f}); {opp} allows {signed(oe['defense']['epa_' + best]['value'])} (mean {LEAGUE['defense'][best]:+.2f}). Compared before selection: {compared('advantage')}. Unadjusted Sumer rates with no football mechanism established: a screening candidate, not an efficiency or betting edge.",
        f"- **Primary Matchup Risk (screening candidate):** {opp} {risk} opportunity {scores['risk'][risk]:+.2f} EPA above compatible baselines: {opp} {signed(oe['offense']['epa_' + risk]['value'])} EPA/{risk} (mean {LEAGUE['offense'][risk]:+.2f}); {e['team']} allows {signed(d['epa_' + risk]['value'])} (mean {LEAGUE['defense'][risk]:+.2f}). Compared before selection: {compared('risk')}. Personnel, opponent adjustment and a named mechanism can overturn the pooled comparison.",
        f"- **Active Falsifiers (pre-registered in [{HYPOTHESES.split('/')[-1]}]({HYPOTHESES})):** In the next played game, the {best} lever is contradicted if {cutoff(e['team'], best)}; the {risk} exposure is downgraded if {cutoff(opp, risk)}. Clearing a cutoff is directional support only; it neither confirms the mechanism nor calibrates a model. Definitions in {METHOD}.",
        '- **Current Availability Adjustment:** Own: ' + qb_avail + ' Opponent: see the opponent profile Section 4. Unresolved critical skill inputs: ' + ('Mike Evans (QUESTIONABLE, DNP all week); Deebo Samuel OUT.' if code == 'SF' else 'Stefon Diggs (QUESTIONABLE); Jacory Croskey-Merritt OUT, backfield split between Rachaad White and Austin Ekeler.'),
        '- **Uncertainty & Gating Flags:** Five-game Sumer rates are provisional and unadjusted. UNVERIFIED: route shares, YPRR, Sharp windows, sack conversion, final inactives. Critical inputs for any BET: starting QBs (both listed first, no designation), SF WR availability (Evans), WAS RB/WR availability (Croskey-Merritt out, Diggs questionable). Levi\'s Stadium is open-air; check weather before kickoff. Price only through `track_a_evaluator.evaluate()`; this profile contains no projections or picks.', '']
    return '\n'.join(lines)


def designation_line(r):
    return f"{r['position']} {r['name']}: {designation(r)}" + (f" — {r['injury']}" if r['injury'] else '')


def metrics_line(e, side):
    r = e[side]
    labels = ['EPA/play', 'EPA/pass' + (' allowed' if side == 'defense' else ''), 'EPA/rush' + (' allowed' if side == 'defense' else ''), 'Provider success' + (' allowed' if side == 'defense' else '')]
    keys = ['epa_play', 'epa_pass', 'epa_rush', 'success']
    return ' | '.join(f"{label} **{r[k]['value'] if k == 'success' else signed(r[k]['value'])} ({r[k]['rank']})**" for label, k in zip(labels, keys)) + '; Weeks 1–5.'


def main(dry_run=False):
    release = load_json(PROFILES / 'active-release.json')
    expected = {x['file']: x['sha256'] for x in release['files']}
    slugs = sorted(DATA)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for s in slugs:
        for ext in ('.md', '.json'):
            src = PROFILES / f'{s}{ext}'
            dest = ARCHIVE / src.name
            if not dest.exists():
                assert sha256_file(src) == expected[f'2026/{src.name}'], f'{src.name} differs from the published release'
                shutil.copy2(src, dest)
    meta = ARCHIVE / 'week5-archive-manifest.json'
    entries = load_json(meta)['files'] if meta.exists() else []
    known = {x['file'] for x in entries}
    for s in slugs:
        for ext in ('.md', '.json'):
            name = f'{s}{ext}'
            if name not in known:
                entries.append(dict(file=name, sha256=sha256_file(ARCHIVE / name),
                                    archived_at=datetime.now(timezone.utc).isoformat(),
                                    reason='scoped Week 6 MNF refresh (WAS @ SF)'))
    atomic_write_text(meta, json.dumps(dict(files=entries), indent=2))
    instant = datetime.now(timezone.utc)
    now = instant.strftime('%Y-%m-%d %H:%M UTC') + ' / ' + instant.astimezone(timezone(timedelta(hours=-4))).strftime('%Y-%m-%d %I:%M %p EDT')
    pair = {'san-francisco-49ers': 'washington-commanders', 'washington-commanders': 'san-francisco-49ers'}
    rendered = {s: profile(DATA[s], DATA[pair[s]], now) for s in slugs}
    hypotheses = {s: hypothesis_record(DATA[s], DATA[pair[s]], instant.isoformat()) for s in slugs}
    sys.path.insert(0, str(ENGINE))
    from convert_profile import convert
    staging = Path(tempfile.mkdtemp(prefix='.staging-mnf-', dir=PROFILES))
    try:
        for s, text in rendered.items():
            atomic_write_text(staging / f'{s}.md', text)
        for s in slugs:
            data = convert(staging / f'{s}.md', link_root=PROFILES).model_dump(mode='json')
            warnings = [m for m in data['metrics'] if m.get('warnings')]
            atomic_write_text(staging / f'{s}.json', json.dumps(data, indent=2, ensure_ascii=False) + '\n')
            print(s, data['counts'], 'metric warnings:', [(m['key'], m['warnings']) for m in warnings][:12])
        if dry_run:
            for s in slugs:
                shutil.copy2(staging / f'{s}.md', ROOT / f'.preview-{s}.md')
            return
        for s in slugs:
            for ext in ('.md', '.json'):
                os.replace(staging / f'{s}{ext}', PROFILES / f'{s}{ext}')
        atomic_write_text(PROFILES / HYPOTHESES, json.dumps(hypotheses, indent=2, ensure_ascii=False))
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    files = []
    for x in release['files']:
        p = PROFILES.parent / x['file']
        if p.name in {f'{s}{ext}' for s in slugs for ext in ('.md', '.json')}:
            x = dict(file=x['file'], sha256=sha256_file(p))
        files.append(x)
    supplements = [s for s in release.get('supplements', []) if s.get('generator') != 'apply_week6_mnf_refresh.py']
    supplements.append(dict(generator='apply_week6_mnf_refresh.py', released_at=instant.isoformat(),
                            scope='San Francisco 49ers and Washington Commanders (Week 6 Monday night)',
                            files=[f'2026/{s}{ext}' for s in slugs for ext in ('.md', '.json')] + ['2026/' + HYPOTHESES],
                            evidence_sha256=sha256_file(ROOT / 'week6-mnf-refresh-evidence.json'),
                            source_manifest_sha256=sha256_file(ROOT / 'week6-mnf-source-manifest.json'),
                            hypotheses_sha256=sha256_file(PROFILES / HYPOTHESES)))
    release = dict(release, files=files, supplements=supplements)
    atomic_write_text(PROFILES / 'active-release.json', json.dumps(release, indent=2))
    print('Published SF/WAS Week 6 profiles + JSON; archived Week 5 copies; registered Week 6 hypotheses; updated active-release.json.')


if __name__ == '__main__':
    main(dry_run='--dry-run' in sys.argv)
