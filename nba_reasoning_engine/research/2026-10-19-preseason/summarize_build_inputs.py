"""Compact, local-only evidence inspection for the opening profile build."""
import json
import re
import sys
from pathlib import Path
from inspect_batch import rows

ROOT = Path(__file__).resolve().parents[2]
SEASON = ROOT / 'team_profiles/2026-27'
STATE = json.loads((ROOT / 'data/nba/2026-27/state.json').read_text())
players = rows('players_base.json')
teams = rows('teams_advanced.json')
for abbr in sys.argv[1:]:
    current = STATE['teams'][abbr]
    t = next(r for r in teams if any(p['TEAM_ID'] == r['TEAM_ID'] and p['TEAM_ABBREVIATION'] == abbr for p in players))
    slug = re.sub(r'[^a-z0-9]+', '-', t['TEAM_NAME'].lower()).strip('-')
    if abbr=='LAC':slug='los-angeles-clippers'
    data = (SEASON / 'data' / (slug + '.md')).read_text(encoding='utf-8')
    old = (SEASON / (slug + '.md')).read_text(encoding='utf-8')
    print('\n###', abbr, t['TEAM_NAME'], current['head_coach'])
    print(data[data.index('## Team metrics'):data.index('## Offensive play types')])
    print(data[data.index('## Departed'):data.index('## Next games')] if '## Departed' in data else 'No listed departures')
    print('PRESEASON', {k:t[k] for k in ['GP','OFF_RATING','DEF_RATING','PACE','EFG_PCT','TM_TOV_PCT','OREB_PCT']})
    print('CURRENT PLAYERS', [{k:p[k] for k in ['PLAYER_NAME','GP','MIN','PTS','REB','AST','FGA','FG3A']} for p in sorted(players,key=lambda r:r['MIN'], reverse=True) if p['TEAM_ABBREVIATION']==abbr and str(p['PLAYER_ID']) in current['roster']])
    print('ABSENT', [name for pid,name in current['roster'].items() if not any(str(p['PLAYER_ID'])==pid and p['TEAM_ABBREVIATION']==abbr for p in players)])
    print('PRIOR IDENTITY\n',old)
