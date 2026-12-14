import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def rows(name):
    d=json.loads((ROOT/name).read_text(encoding='utf-8'))
    t=d.get('response',d)['resultSets'][0]
    return [dict(zip(t['headers'],r)) for r in t['rowSet']]
if __name__=='__main__':
    players=rows('players_base.json')
    for t in rows('teams_advanced.json'):
        ps=[r for r in players if r['TEAM_ID']==t['TEAM_ID']]
        if not ps or ps[0]['TEAM_ABBREVIATION'] not in sys.argv[1:]:continue
        print({k:t[k] for k in ['TEAM_NAME','GP','OFF_RATING','DEF_RATING','PACE','EFG_PCT','TM_TOV_PCT','OREB_PCT']})
        print([{k:r[k] for k in ['PLAYER_NAME','GP','MIN','PTS','REB','AST','FG3A']} for r in sorted(ps,key=lambda r:r['MIN'],reverse=True)[:10]])
