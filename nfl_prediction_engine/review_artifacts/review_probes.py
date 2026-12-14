"""Offline counterexamples for the October 6 NFL review; does not modify engine inputs.

Run with Python and NumPy, SciPy, Pydantic installed; see the review for tested versions.
"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
from scipy import stats
import sports_sim as ss
import sim_toolkit as standalone
from convert_profile import convert, parse_bullet, extract_weapons_from_table
from schema_validator import TeamProfile, Metric

out = {}
n, p = ss.nb_params(6, 9)
got = ss.prop_over_under_push(6, 6.5, 'negbin', sd=3)
out['negative_binomial_half_line'] = {'actual': got, 'expected_over': float(stats.nbinom.sf(6,n,p)),
    'misallocated_mass_at_7': float(stats.nbinom.pmf(7,n,p)),
    'standalone_actual': standalone.prop_over_under_push(6,6.5,'negbin',sd=3)}
got = ss.prop_over_under_push(50, 50, 'normal', sd=15)
out['normal_whole_line'] = {'actual': got, 'continuous_over': .5,
    'rounded_integer_push': float(stats.norm.cdf(50.5,50,15)-stats.norm.cdf(49.5,50,15)),
    'rounded_integer_under':float(stats.norm.cdf(49.5,50,15))}
out['nonfinite_anchor'] = ss.market_anchor_check(float('nan'), float('nan'), -3, 44)
out['invalid_inputs'] = {'shrink_weight_2':ss.shrink_to_market(.8,.5,2),
    'kelly_probability_2':ss.kelly(2,-110),
    'normal_sd_zero':ss.normal_game(0,44,'NFL',margin_sd=0)['margin_sd'],
    'additive_devig_negative':ss.devig([-200,-200,10000],method='additive').tolist()}
out['fair_complete_market'] = {}
try:
    out['fair_complete_market']['result'] = ss.devig([100,100]).tolist()
except Exception as exc:
    out['fair_complete_market']['error'] = str(exc)
out['edge_vs_profit'] = {'post_shrink_p':.52,'market_fair':.5,'edge':.02,
    'ev_at_minus110':ss.ev_per_unit(.52,-110)}
win,push,loss=.48,.10,.42
out['push_ev_composition'] = {'win':win,'push':push,'loss':loss,
    'binary_ev':ss.ev_per_unit(win,-110),'correct_ev':win*(100/110)-loss,
    'conditional_kelly':ss.kelly(win/(win+loss),-110),'unconditional_kelly':ss.kelly(win,-110)}
out['copula_nonunit_diagonal'] = {'actual_joint':ss.correlated_parlay([.8,.8],corr_matrix=np.eye(2)*4),
    'intended_independent_joint':.64}
final,dd=ss.drawdown_sim(0,n_bets=3,n_sims=2)
out['drawdown_starting_zero']={'final':final.tolist(),'actual_drawdown':dd.tolist(),'expected_drawdown':[3,3]}
out['brier_broadcast']={'actual':ss.brier([[.9],[.1]],[1,0]),'expected_aligned':ss.brier([.9,.1],[1,0])}
out['key_model_moments']=[]
for mean in (0,3,7,14):
    grid=np.arange(-160,161)
    masses=np.array([ss.nfl_spread_cover_prob(mean,-int(m))['p_push'] for m in grid])
    actual_mean=float(np.dot(grid,masses))
    out['key_model_moments'].append({'location_input':mean,'sd_input':13.5,'mass':float(masses.sum()),
        'actual_mean':actual_mean,'actual_sd':float(np.sqrt(np.dot((grid-actual_mean)**2,masses)))})
profile=convert(ROOT/'team_profiles/2026/indianapolis-colts.md')
out['colts_weapons']=[w.model_dump() for w in profile.weapons]
out['colts_formations']=[m.model_dump() for m in profile.metrics if m.raw=='4-3']
out['colts_bundled_rank']=[m.model_dump() for m in profile.metrics if 'T-21/32' in m.raw]
out['unsourced_numeric_marked_verified']=parse_bullet('**EPA:** **0.33** (UNVERIFIED estimate)','Offense').model_dump()
out['route_share_as_count']=[w.model_dump() for w in extract_weapons_from_table([
    '| Player | Route Share | YPRR | Status / Role Note |','|---|---|---|---|',
    '| Example | 80% | 1.5 | 100 provider routes; OUT |'])]
out['empty_profile_accepted']=bool(TeamProfile(team='Example',season=2026,snapshot={}))
out['nan_metric_accepted']=str(Metric(context='EPA',raw='NaN',value=float('nan')).value)
out['invalid_rank_accepted']=Metric(context='rank',raw='33/32',kind='rank',rank='33/32').rank
print(json.dumps(out,indent=2,allow_nan=True))
