"""Capture separate preseason evidence; never replace regular-season engine inputs."""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.append(str(Path(__file__).resolve().parents[2] / '.venv' / 'Lib' / 'site-packages'))
from nba_api.stats.endpoints import leaguedashteamstats, leaguedashplayerstats, playergamelogs

ROOT = Path(__file__).resolve().parent
def main():
    jobs = [
        ('teams_base', leaguedashteamstats.LeagueDashTeamStats, dict(measure_type_detailed_defense='Base')),
        ('teams_advanced', leaguedashteamstats.LeagueDashTeamStats, dict(measure_type_detailed_defense='Advanced')),
        ('players_base', leaguedashplayerstats.LeagueDashPlayerStats, dict(measure_type_detailed_defense='Base')),
        ('players_advanced', leaguedashplayerstats.LeagueDashPlayerStats, dict(measure_type_detailed_defense='Advanced')),
    ]
    statuses = []
    for name, cls, params in jobs:
        stamp = datetime.now(ZoneInfo('America/Indianapolis')).isoformat()
        try:
            result = cls(season='2026-27', season_type_all_star='Pre Season', per_mode_detailed='PerGame', timeout=25, **params).get_dict()
            (ROOT / (name + '.json')).write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')
            rows = sum(len(t.get('rowSet', [])) for t in result.get('resultSets', []))
            statuses.append(dict(name=name, retrieved_at=stamp, season='2026-27', season_type='Pre Season', status='ok' if rows else 'empty', rows=rows))
        except Exception as exc:
            statuses.append(dict(name=name, attempted_at=stamp, season='2026-27', season_type='Pre Season', status='failed', error=str(exc)))
        (ROOT / 'fetch-status.json').write_text(json.dumps(statuses, indent=2), encoding='utf-8')
        print(statuses[-1], flush=True)
if __name__ == '__main__':
    main()
