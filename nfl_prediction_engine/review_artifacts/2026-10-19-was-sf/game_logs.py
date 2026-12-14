"""Per-player game logs (nflverse PBP 2025 + 2026 regular season) for WAS @ SF prop research."""
import csv, gzip, json, sys
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / 'team_profiles/2026/sources'
FILES = {2025: SRC / 'nflverse-pbp-2025-2026-10-19.csv.gz', 2026: SRC / 'nflverse-pbp-2026-2026-10-19.csv.gz'}
PLAYERS = {  # pbp short name, 2026 team
    'G.Kittle': 'SF', 'C.McCaffrey': 'SF', 'B.Purdy': 'SF', 'M.Evans': 'SF', 'K.Black': 'SF', 'J.Cowing': 'SF',
    'J.Daniels': 'WAS', 'R.White': 'WAS', 'T.McLaurin': 'WAS', 'S.Diggs': 'WAS', 'A.Ekeler': 'WAS', 'C.Okonkwo': 'WAS',
    'A.Williams': 'WAS', 'D.Brown': 'WAS', 'B.Cooks': 'SF', 'J.Watkins': 'SF', 'T.Burks': 'WAS', 'C.Kirk': 'SF', 'K.Juszczyk': 'SF', 'D.Robinson': 'SF', 'J.McNichols': 'WAS', 'J.Croskey-Merritt': 'WAS', 'J.Lane': 'WAS'}
def f(x):
    try: return float(x)
    except (TypeError, ValueError): return 0.0
logs = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
meta = {}
teamdb = defaultdict(float)
for season, path in FILES.items():
    with gzip.open(path, 'rt', encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            if r['season_type'] != 'REG' or r['play_type'] not in ('pass', 'run', 'qb_spike') or r['two_point_attempt'] == '1' or r['play_deleted'] == '1':
                continue
            gid, team = r['game_id'], r['posteam']
            meta[gid] = (season, int(r['week']), r['game_date'], r['home_team'], r['away_team'])
            if r['pass_attempt'] == '1' or r['sack'] == '1' or r['qb_scramble'] == '1':
                teamdb[(gid, team)] += 1
            if r['play_type'] == 'pass' and r['receiver_player_name'] and r['sack'] != '1':
                k = (r['receiver_player_id'], r['receiver_player_name'], team)
                g = logs[k][gid]; g['targets'] += 1
                if r['complete_pass'] == '1':
                    g['receptions'] += 1; g['receiving_yards'] += f(r['receiving_yards'])
                    g['longest_reception'] = max(g['longest_reception'], f(r['receiving_yards']))
                g['air_yards'] += f(r['air_yards'])
            if r['play_type'] == 'pass' and r['passer_player_name'] and r['pass_attempt'] == '1' and r['sack'] != '1':
                k = (r['passer_player_id'], r['passer_player_name'], team)
                g = logs[k][gid]; g['passing_attempts'] += 1
                if r['complete_pass'] == '1':
                    g['completions'] += 1; g['passing_yards'] += f(r['passing_yards'])
                g['passing_tds'] += r['pass_touchdown'] == '1'
                g['interceptions'] += r['interception'] == '1'
            if r['sack'] == '1' and r['passer_player_name']:
                k = (r['passer_player_id'], r['passer_player_name'], team)
                logs[k][gid]['sacks_taken'] += 1
            if r['play_type'] == 'run' and r['rusher_player_name'] and r['qb_kneel'] != '1':
                k = (r['rusher_player_id'], r['rusher_player_name'], team)
                g = logs[k][gid]; g['carries'] += 1; g['rushing_yards'] += f(r['rushing_yards'])
                g['scrambles'] += r['qb_scramble'] == '1'
            if r['play_type'] == 'qb_spike' and r['passer_player_name']:
                pass
out = {}
for (pid, name, team), games in logs.items():
    if name not in PLAYERS:
        continue
    key = name
    rows = []
    for gid, g in games.items():
        season, week, date, home, away = meta[gid]
        rows.append(dict(pid=pid, game_id=gid, season=season, week=week, date=date, team=team,
                         opponent=away if team == home else home, team_dropbacks=teamdb[(gid, team)], **{k: v for k, v in g.items()}))
    out.setdefault(key, {'ids': set(), 'rows': []})
    out[key]['ids'].add(pid)
    out[key]['rows'] += rows
for k, v in out.items():
    v['ids'] = sorted(v['ids'])
    v['rows'].sort(key=lambda x: (x['season'], x['week']))
(HERE / 'game_logs.json').write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print('==', k, v['ids'], len(v['rows']))
    for r in v['rows'][-12:]:
        print('  ', r['season'], r['week'], r['team'], 'v', r['opponent'], {kk: int(vv) for kk, vv in r.items() if kk in ('targets','receptions','receiving_yards','carries','rushing_yards','passing_attempts','completions','passing_yards','passing_tds','team_dropbacks','scrambles')})
