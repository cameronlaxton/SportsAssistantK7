"""WAS @ SF (2026-10-19) rating sensitivity: same fitted method, different play sets.

Scenarios are QB/input sensitivities, not tuning toward the market:
  base        ratings before week 6 (published build)
  no_wk4_was  drop Washington's Week 4 offensive plays (Kaliakmanis took 34 of 41 dropbacks
              after Mariota's injury; Daniels starts tonight)
  thru_wk6    include every completed Week 6 Sunday game (ratings 'before week 7' style)
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1]
sys.path.insert(0, str(ENGINE))
import team_ratings_build as trb
from sports_sim.team_ratings import nfl_rating_projection

params = json.loads((ENGINE / 'team_profiles/2026/ratings/rating-params.json').read_text())
hp, mp = params['hyperparameters'], params['mapping']
p25_path, _ = trb.resolve('nflverse-pbp-2025')
p26_path, src26 = trb.resolve('nflverse-pbp-2026')
games = trb.load_games(trb.resolve('nflverse-games')[0])
teams = trb.teams_of(games, 2026)
p25, p26 = trb.load_plays(p25_path), trb.load_plays(p26_path)
prior = trb.prior_from(trb.season_final(teams, p25), hp['rho_off'], hp['rho_def'])

def run(plays, week):
    wf = trb.WalkForward(teams, plays, week - 1)
    r = wf.before(week, prior, hp['lam_off'], hp['lam_def'])
    proj = nfl_rating_projection(r.off['SF'], r.def_['SF'], r.off['WAS'], r.def_['WAS'],
                                 points_per_epa=mp['points_per_epa'], hfa=mp['hfa'],
                                 total_intercept=mp['total_intercept'], total_per_epa=mp['total_per_epa'])
    return dict(margin_home=round(proj['margin'], 2), total=round(proj['total'], 2),
                SF=dict(off=round(r.off['SF'], 4), def_=round(r.def_['SF'], 4)),
                WAS=dict(off=round(r.off['WAS'], 4), def_=round(r.def_['WAS'], 4)))

mask = ~((p26.week == 4) & (np.array(p26.offense) == 'WAS'))
out = dict(source=src26,
           base=run(p26, 6),
           no_wk4_was=run(p26.subset(mask), 6),
           thru_wk6=run(p26, 7),
           thru_wk6_no_wk4_was=run(p26.subset(mask), 7),
           prior_only=dict(SF=dict(off=prior['off']['SF'], def_=prior['def_']['SF']),
                           WAS=dict(off=prior['off']['WAS'], def_=prior['def_']['WAS'])))
(HERE / 'ratings_scenarios.json').write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=1))
