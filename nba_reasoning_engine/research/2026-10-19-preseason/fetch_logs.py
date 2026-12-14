import json, sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parent
sys.path.append(str(ROOT.parents[1]/'.venv'/'Lib'/'site-packages'))
from nba_api.stats.endpoints.leaguegamelog import LeagueGameLog
for kind in ['T','P']:
    stamp=datetime.now(ZoneInfo('America/Indianapolis')).isoformat()
    result=LeagueGameLog(season='2026-27',season_type_all_star='Pre Season',player_or_team_abbreviation=kind,timeout=30).get_dict()
    (ROOT/f'logs_{kind}.json').write_text(json.dumps({'retrieved_at':stamp,'response':result},ensure_ascii=False),encoding='utf-8')
    print(kind,len(result['resultSets'][0]['rowSet']),flush=True)
