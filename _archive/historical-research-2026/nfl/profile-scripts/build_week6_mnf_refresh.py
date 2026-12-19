"""Build Week 6 Monday-night (WAS @ SF) profile evidence from verified captures.

Scoped companion to build_week5_refresh.py for the two teams that play on October 19,
2026. Every capture is resolved through week6-mnf-source-manifest.json and its bytes and
SHA-256 are verified before use. No profile is written here.

Changes from the Week 5 build, each disclosed in the profiles and WEEK6-MNF-VERIFICATION.md:
* Sumer's player pages no longer render table rows server-side (captured HTML holds only
  the glossary), so QB/RB/receiver usage is computed from nflverse play-by-play instead of
  Sumer player rows. Route share and YPRR therefore stay UNVERIFIED.
* Sharp tables no longer state a sample window on the captured page; values are recorded
  with the window UNVERIFIED.
* Injury designations come from the official Week 6 team reports (Thu/Fri/Sat), which are
  final designations for a Monday game.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from statistics import mean
import csv
import gzip
import io
import json
import re

from build_oct3_refresh import table_rows, text_lines, clean, num
from build_pfr_week1_2 import normalized_name
from capture_lib import atomic_write_text, load_json, resolve_capture
from reconcile_week2 import TEAMS

ROOT = Path(__file__).resolve().parent
ET = timezone(timedelta(hours=-4))
MANIFEST = load_json(ROOT / 'week6-mnf-source-manifest.json')
SLUGS = {'SF': 'san-francisco-49ers', 'WAS': 'washington-commanders'}
NAMES = {'SF': 'San Francisco 49ers', 'WAS': 'Washington Commanders'}
NFLVERSE_NAME = {'SEA': 'Seattle Seahawks', 'NYG': 'New York Giants', 'SF': 'San Francisco 49ers',
                 'WAS': 'Washington Commanders'}
WINDOW_WEEKS = ('1', '2', '3', '4', '5')
PREV_WEEK = '05'
REQUIRED = {'nflverse-pbp', 'ftn-charting', 'nflverse-games', 'nfl-week6', 'nfl-injuries',
            'sumer-offense', 'sumer-defense', 'sumer-personnel',
            'sharp-offensive-line', 'sharp-defensive-line', 'sharp-offensive-tendencies',
            'sharp-defensive-tendencies', 'sharp-coverage',
            'official-sf-depth', 'official-was-depth', 'official-sf-coaches', 'official-was-coaches',
            'official-sf-injuries', 'official-was-injuries', 'official-was-week6-status'}


def capture(key):
    return resolve_capture(MANIFEST, key, ROOT)


def read(key):
    return capture(key).read_text(encoding='utf-8')


def pbp_rows():
    with gzip.open(capture('nflverse-pbp'), 'rt', encoding='utf-8') as fh:
        return [r for r in csv.DictReader(fh) if r['season'] == '2026' and r['season_type'] == 'REG']


def live(rows):
    return [r for r in rows if r['play_type'] in ('pass', 'run') and r['qb_kneel'] != '1' and r['qb_spike'] != '1'
            and r['two_point_attempt'] != '1' and r['play_deleted'] != '1' and num(r, 'epa') is not None]


def is_dropback(r):
    return r['qb_dropback'] == '1' or r['pass'] == '1'


def game_rates(rows):
    lv = live(rows)
    passed = [r for r in lv if is_dropback(r)]
    ran = [r for r in lv if r['play_type'] == 'run' and r['qb_scramble'] != '1']
    return dict(epa_play=mean(num(r, 'epa') for r in lv), success=100 * mean(num(r, 'epa') > 0 for r in lv),
                pass_epa=mean(num(r, 'epa') for r in passed) if passed else None, pass_n=len(passed),
                run_epa=mean(num(r, 'epa') for r in ran) if ran else None, run_n=len(ran),
                plays=len(lv), turnovers=sum(r['interception'] == '1' or r['fumble_lost'] == '1' for r in lv))


def sumer_table(key):
    rows = table_rows(read('sumer-' + key))
    return {re.sub(r'^\d+\s*\.\s*', '', r[0]): r for r in rows if len(r) > 6 and r[1] == '2026'}


def rank(rows, index, team, higher):
    value = float(rows[team][index].rstrip('%'))
    vals = [float(r[index].rstrip('%')) for r in rows.values()]
    ahead = sum(v > value if higher else v < value for v in vals)
    return f"{'T-' if vals.count(value) > 1 else ''}{ahead + 1}/32"


def provider_label(key):
    lines = text_lines(read(key))
    i = next((j for j, s in enumerate(lines) if s.startswith('Last Updated')), None)
    return lines[i + 1] if i is not None and i + 1 < len(lines) else 'UNVERIFIED'


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def schedule_entry(home, away):
    chunks = []
    for raw in re.findall(r'self\.__next_f\.push\((\[.*?\])\)</script>', read('nfl-week6')):
        try:
            a = json.loads(raw)
            if isinstance(a[1], str):
                chunks.append(a[1])
        except (ValueError, IndexError):
            pass
    for line in ''.join(chunks).splitlines():
        try:
            objs = list(walk(json.loads(line.split(':', 1)[1])))
        except (ValueError, IndexError):
            continue
        for o in objs:
            if (o.get('week') == 6 and o.get('season') == 2026 and 'venue' in o and isinstance(o.get('homeTeam'), dict)
                    and o['homeTeam'].get('fullName') == home and o['awayTeam'].get('fullName') == away):
                when = datetime.fromisoformat(o['time'].replace('Z', '+00:00')).astimezone(ET)
                return dict(id=o['id'], home=home, away=away, time_utc=o['time'], local_date=when.date().isoformat(),
                            local_time=when.strftime('%I:%M %p').lstrip('0'), venue=o['venue'],
                            neutral_site=o['neutralSite'], status=o['status'])
    raise AssertionError('WAS @ SF not found in the NFL Week 6 schedule capture')


def injury_table(key, section_code):
    """The official team page lists both clubs; take the block whose players match the club."""
    blocks, current = [], None
    for r in table_rows(read(key)):
        if r[:3] == ['Player', 'Position', 'Injury']:
            current = []
            blocks.append(current)
            continue
        if current is not None and len(r) == 7:
            current.append(dict(zip(('name', 'position', 'injury', 'thu', 'fri', 'sat', 'game_status'), r)))
    return blocks


def team_injuries():
    sf_blocks = injury_table('official-sf-injuries', 'SF')
    was_blocks = injury_table('official-was-injuries', 'WAS')
    names = lambda b: {normalized_name(x['name']) for x in b}
    sf = next(b for b in sf_blocks if normalized_name('Nick Bosa') in names(b))
    was = next(b for b in was_blocks if normalized_name('Jayden Daniels') in names(b))
    # Both official pages carry both clubs; they must agree on every row (positions may be abbreviated differently).
    sf_alt = next(b for b in was_blocks if normalized_name('Nick Bosa') in names(b))
    was_alt = next(b for b in sf_blocks if normalized_name('Jayden Daniels') in names(b))
    strip = lambda b: sorted((x['name'], x['thu'], x['fri'], x['sat'], x['game_status']) for x in b)
    assert strip(sf) == strip(sf_alt) and strip(was) == strip(was_alt), 'official injury pages disagree'
    status_text = '\n'.join(text_lines(read('official-was-week6-status')))
    published = re.search(r'"datePublished"\s*:\s*"([^"]+)"', read('official-was-week6-status'))[1]
    for name in ('Jacory Croskey-Merritt', 'Javontae Jean-Baptiste', 'Charles Omenihu', 'Marcus Mariota'):
        assert name in status_text and next(x for x in was if x['name'] == name)['game_status'] == 'OUT'
    return {'SF': sf, 'WAS': was}, published


def depth(code):
    rows = table_rows(read(f'official-{code.lower()}-depth'))
    out = []
    for r in rows:
        if not r or r[0] in ('Position',):
            continue
        out.append([r[0]] + [c for c in r[1:] if c])
    return out


def player_usage(rows, code, games):
    """Per-player receiving/rushing usage from nflverse PBP (statistical plays, no 2-pt)."""
    stat = [r for r in rows if r['posteam'] == code and r['play_type'] in ('pass', 'run', 'qb_spike')
            and r['two_point_attempt'] != '1' and r['play_deleted'] != '1']
    targets = [r for r in stat if r['play_type'] == 'pass' and r['receiver_player_id']]
    team_targets = len(targets)
    team_air = sum(num(r, 'air_yards') or 0 for r in targets)
    rec = defaultdict(lambda: dict(targets=0, receptions=0, yards=0.0, air_yards=0.0, explosive=0, epa=0.0, games=Counter(), td=0))
    names = {}
    for r in targets:
        p = rec[r['receiver_player_id']]
        names[r['receiver_player_id']] = r['receiver_player_name']
        p['targets'] += 1
        p['air_yards'] += num(r, 'air_yards') or 0
        p['epa'] += num(r, 'epa') or 0
        p['games'][r['game_id']] += 1
        if r['complete_pass'] == '1':
            y = num(r, 'receiving_yards') or 0
            p['receptions'] += 1
            p['yards'] += y
            p['explosive'] += y >= 20
        p['td'] += r['pass_touchdown'] == '1'
    rush = defaultdict(lambda: dict(carries=0, yards=0.0, epa=0.0, success=0, games=Counter(), td=0))
    for r in stat:
        if r['play_type'] == 'run' and r['rusher_player_id'] and r['qb_kneel'] != '1':
            q = rush[r['rusher_player_id']]
            names[r['rusher_player_id']] = r['rusher_player_name']
            q['carries'] += 1
            q['yards'] += num(r, 'rushing_yards') or 0
            q['epa'] += num(r, 'epa') or 0
            q['success'] += (num(r, 'epa') or 0) > 0
            q['games'][r['game_id']] += 1
            q['td'] += r['rush_touchdown'] == '1'
    receivers = sorted(({'id': k, 'pbp_name': names[k], **v, 'games': len(v['games']),
                         'target_share': 100 * v['targets'] / team_targets,
                         'air_share': 100 * v['air_yards'] / team_air if team_air else None}
                        for k, v in rec.items()), key=lambda x: -x['targets'])
    rushers = sorted(({'id': k, 'pbp_name': names[k], **v, 'games': len(v['games']),
                       'epa_per_carry': v['epa'] / v['carries'], 'success_rate': 100 * v['success'] / v['carries']}
                      for k, v in rush.items()), key=lambda x: -x['carries'])
    return dict(team_targets=team_targets, team_air_yards=team_air, receivers=receivers, rushers=rushers)


def qb_usage(rows, code):
    lv = live([r for r in rows if r['posteam'] == code])
    by = defaultdict(list)
    for r in lv:
        if is_dropback(r):
            pid, name = (r['passer_player_id'] or r['rusher_player_id']), (r['passer_player_name'] or r['rusher_player_name'])
        elif r['play_type'] == 'run' and r['qb_scramble'] != '1':
            continue
        else:
            continue
        if pid:
            by[(pid, name)].append(r)
    designed = defaultdict(list)
    for r in lv:
        if r['play_type'] == 'run' and r['qb_scramble'] != '1' and (r['rusher_player_id'], r['rusher_player_name']) in by:
            designed[(r['rusher_player_id'], r['rusher_player_name'])].append(r)
    out = []
    for key, db in by.items():
        att = [r for r in db if r['pass_attempt'] == '1' and r['sack'] != '1']
        comp = sum(r['complete_pass'] == '1' for r in att)
        air = [num(r, 'air_yards') for r in att if num(r, 'air_yards') is not None]
        qbp = db + designed.get(key, [])
        out.append(dict(id=key[0], pbp_name=key[1], dropbacks=len(db), qb_plays=len(qbp),
                        epa_per_qb_play=mean(num(r, 'epa') for r in qbp), epa_per_dropback=mean(num(r, 'epa') for r in db),
                        attempts=len(att), completion=100 * comp / len(att) if att else None,
                        adot=mean(air) if air else None, sacks=sum(r['sack'] == '1' for r in db),
                        scrambles=sum(r['qb_scramble'] == '1' for r in db),
                        scramble_rate=100 * sum(r['qb_scramble'] == '1' for r in db) / len(db),
                        games=sorted({r['game_id'] for r in db}),
                        cpoe=mean(num(r, 'cpoe') for r in att if num(r, 'cpoe') is not None) if att else None))
    return sorted(out, key=lambda x: -x['dropbacks'])


def main(out_dir=ROOT):
    problems = [k for k in REQUIRED if k not in {e['key'] for e in MANIFEST}]
    assert not problems, problems
    rows = pbp_rows()
    assert len({(r['game_id'], r['play_id']) for r in rows}) == len(rows)
    games = defaultdict(list)
    for r in rows:
        games[r['game_id']].append(r)
    completed_weeks = Counter(g.split('_')[1] for g in games)
    window_rows = [r for r in rows if r['week'] in WINDOW_WEEKS]
    window_games = {g for g in games if g.split('_')[1] in ('01', '02', '03', '04', '05')}
    assert len(window_games) == 79, len(window_games)  # 16+16+16+16+15 (Week 5 had two byes)
    league_all = game_rates(rows)              # every completed 2026 game in the capture
    league_window = game_rates(window_rows)    # Weeks 1-5
    off, defense = sumer_table('offense'), sumer_table('defense')
    assert set(off) == set(defense) == set(TEAMS)
    personnel = defaultdict(dict)
    samples = {}
    personnel_issues = []
    for r in table_rows(read('sumer-personnel')):
        if len(r) < 6 or r[1] != '2026':
            continue
        name = re.sub(r'^\d+\s*\.\s*', '', r[0])
        samples[name] = int(r[3])
        rate = float(r[5].rstrip('%'))
        expected = 100 * int(r[4]) / int(r[3])
        valid = abs(rate - expected) <= 0.011
        if not valid:
            personnel_issues.append(dict(team=name, group=r[2], published=rate, calculated=expected))
        if r[2] in ('11', '12', '13', '21'):
            personnel[name][r[2]] = r[5] if valid else 'UNVERIFIED'
    assert set(samples) == set(TEAMS)
    league = {side: {v: mean(float(t[{'pass': 5, 'rush': 6}[v]]) for t in tbl.values()) for v in ('pass', 'rush')}
              for side, tbl in (('offense', off), ('defense', defense))}
    sharp = {}
    for key in ('offensive-line', 'defensive-line', 'offensive-tendencies', 'defensive-tendencies', 'coverage'):
        table = {}
        for r in table_rows(read('sharp-' + key)):
            if r and r[0] in TEAMS and r[0] not in table:   # first table on the page is the season table
                table[r[0]] = r[1:]
        assert len(table) == 32, (key, len(table))
        sharp[key] = table
    ftn_rows = list(csv.DictReader(capture('ftn-charting').open(encoding='utf-8')))
    ftn = {(r['nflverse_game_id'], r['nflverse_play_id']): r for r in ftn_rows}
    injuries, status_published = team_injuries()
    hyp5 = load_json(ROOT / 'week5-hypotheses.json')
    fixture = schedule_entry('San Francisco 49ers', 'Washington Commanders')
    result = {}
    for code, slug in SLUGS.items():
        team = NAMES[code]
        rr = [r for r in window_rows if r['posteam'] == code]
        gids = sorted(g for g in window_games if code in (games[g][0]['home_team'], games[g][0]['away_team']))
        assert len(gids) == 5, (code, gids)
        record = [0, 0, 0]
        results = []
        for gid in gids:
            last = games[gid][-1]
            hs, aws = int(last['home_score']), int(last['away_score'])
            mine, theirs = (hs, aws) if last['home_team'] == code else (aws, hs)
            record[2 if mine == theirs else 0 if mine > theirs else 1] += 1
            results.append(dict(game_id=gid, home=last['home_team'], away=last['away_team'], home_score=hs, away_score=aws))
        prev = next(g for g in gids if g.split('_')[1] == PREV_WEEK)
        prev_rows = games[prev]
        opp = next(c for c in (prev_rows[0]['home_team'], prev_rows[0]['away_team']) if c != code)
        own_prev = game_rates([r for r in prev_rows if r['posteam'] == code])
        opp_prev = game_rates([r for r in prev_rows if r['posteam'] == opp])
        prev_result = next(x for x in results if x['game_id'] == prev)
        # PROE, tempo and dropbacks with the Week 5 definitions.
        modeled = [r for r in rr if r['play_type'] in ('pass', 'run') and r['qb_spike'] != '1' and r['qb_kneel'] != '1'
                   and r['two_point_attempt'] != '1' and num(r, 'pass_oe') is not None]
        assert all(abs(num(r, 'pass_oe') - 100 * (num(r, 'pass') - num(r, 'xpass'))) < 1e-6 for r in modeled)
        intervals = []
        for gid in gids:
            for a, b in zip(games[gid], games[gid][1:]):
                if not (a['posteam'] == b['posteam'] == code and a['fixed_drive'] == b['fixed_drive'] and a['qtr'] == b['qtr']):
                    continue
                if any(r['play_type'] not in ('pass', 'run') or r['two_point_attempt'] == '1' or r['qb_kneel'] == '1'
                       or r['qb_spike'] == '1' or r['timeout'] == '1' for r in (a, b)):
                    continue
                if any(num(r, 'qtr') > 3 or num(r, 'half_seconds_remaining') <= 120 or num(r, 'score_differential') is None
                       or abs(num(r, 'score_differential')) > 8 for r in (a, b)):
                    continue
                delta = num(a, 'game_seconds_remaining') - num(b, 'game_seconds_remaining')
                if 0 < delta <= 60:
                    intervals.append(dict(game_id=gid, play_id=a['play_id'], next_play_id=b['play_id'], seconds=delta))
        statistical = [r for r in rr if r['play_type'] in ('pass', 'run', 'qb_spike') and r['two_point_attempt'] != '1'
                       and r['play_deleted'] != '1']
        dropbacks = []
        for gid in gids:
            gr = [r for r in statistical if r['game_id'] == gid]
            attempts = sum(r['pass_attempt'] == '1' and r['sack'] != '1' for r in gr)
            sacks = sum(r['sack'] == '1' for r in gr)
            scr = sum(r['qb_scramble'] == '1' for r in gr)
            dropbacks.append(dict(game_id=gid, attempts=attempts, sacks=sacks, scrambles=scr,
                                  spikes=sum(r['qb_spike'] == '1' for r in gr), dropbacks=attempts + sacks + scr))
        fourbase = [r for r in window_rows if r['defteam'] == code and r['play_type'] in ('pass', 'run')
                    and r['two_point_attempt'] != '1' and (r['pass_attempt'] == '1' or r['sack'] == '1' or r['qb_scramble'] == '1')]
        joined = [(r, ftn[(r['game_id'], r['play_id'])]) for r in fourbase if (r['game_id'], r['play_id']) in ftn]
        usable = [(r, f) for r, f in joined if f['n_pass_rushers'] and int(f['n_pass_rushers']) > 0]
        four = dict(n=sum(f['n_pass_rushers'] == '4' for r, f in usable), denominator=len(usable),
                    defensive_dropbacks=len(fourbase), joined=len(joined), games=sorted({r['game_id'] for r, f in usable}),
                    excluded=len(fourbase) - len(usable),
                    rate=100 * sum(f['n_pass_rushers'] == '4' for r, f in usable) / len(usable))
        def rates(table, higher):
            r = table[team]
            return {label: dict(value=r[i], rank=rank(table, i, team, higher))
                    for label, i in [('epa_play', 2), ('epa_pass', 5), ('epa_rush', 6), ('success', 4)]}
        usage = player_usage(window_rows, code, gids)
        qbs = qb_usage(window_rows, code)
        hyp = hyp5[slug]
        result[slug] = dict(
            team=team, code=code, games=gids, results=results,
            record='-'.join(map(str, record[:2])) + ('-' + str(record[2]) if record[2] else ''),
            offense=rates(off, True), defense=rates(defense, False),
            personnel=personnel[team], personnel_plays=samples[team], personnel_issues=[p for p in personnel_issues if p['team'] == team],
            league_sumer_means=league,
            prev_game_id=prev, prev_result=prev_result, prev_opponent=opp,
            week4=own_prev,  # converter compatibility key: the previous completed game (Week 5 here)
            prev_game=own_prev, opponent_prev_game=opp_prev,
            prior_hypotheses=hyp,
            proe=mean(num(r, 'pass_oe') for r in modeled), proe_n=len(modeled),
            tempo=mean(i['seconds'] for i in intervals), tempo_n=len(intervals), tempo_intervals=intervals,
            dropbacks_by_game=dropbacks, dropbacks=sum(d['dropbacks'] for d in dropbacks),
            four_man=four, usage=usage, quarterbacks=qbs,
            depth=depth(code), injuries_week6=injuries[code], injuries_published_status_article=status_published,
            sharp={k: v[team] for k, v in sharp.items()},
            upcoming=fixture)
    meta = dict(built_at=datetime.now(timezone.utc).isoformat(),
                source_manifest='week6-mnf-source-manifest.json',
                sumer_team_label=provider_label('sumer-offense'),
                completed_games_by_week=dict(sorted(completed_weeks.items())),
                league_nflverse_weeks_1_5=league_window,
                league_nflverse_all_completed=league_all,
                personnel_issues=personnel_issues)
    result['_meta'] = meta
    atomic_write_text(Path(out_dir) / 'week6-mnf-refresh-evidence.json', json.dumps(result, indent=2, ensure_ascii=False))
    print(json.dumps(dict(meta={k: v for k, v in meta.items() if k != 'personnel_issues'},
                          teams={s: dict(record=e['record'], offense={k: v for k, v in e['offense'].items()},
                                         defense=e['defense'], prev=e['prev_game'], opp_prev=e['opponent_prev_game'],
                                         proe=round(e['proe'], 2), tempo=round(e['tempo'], 2), dropbacks=e['dropbacks'],
                                         four=round(e['four_man']['rate'], 2), qbs=[(q['pbp_name'], q['dropbacks'], round(q['epa_per_qb_play'], 3)) for q in e['quarterbacks']],
                                         top=[(x['pbp_name'], x['targets'], round(x['target_share'], 1)) for x in e['usage']['receivers'][:7]],
                                         rush=[(x['pbp_name'], x['carries'], round(x['epa_per_carry'], 3)) for x in e['usage']['rushers'][:4]])
                                 for s, e in result.items() if s != '_meta'}), indent=1, default=str))


if __name__ == '__main__':
    main()
