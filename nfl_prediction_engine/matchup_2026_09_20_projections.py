"""Provisional analyst forecast. Assumptions are judgments, not verified observations.
No out-of-sample calibration or independent game-score model is claimed.
"""
import math
import json
from statistics import NormalDist
from pathlib import Path

def imp(o):
    return -o/(100-o) if o<0 else 100/(100+o)
def dec(o):
    return 1+(100/-o if o<0 else o/100)
def fair(odds):
    raw=[imp(o) for o in odds]
    lo,hi=.05,20
    for _ in range(100):
        k=(lo+hi)/2
        if sum(p**k for p in raw)>1: lo=k
        else: hi=k
    return [p**((lo+hi)/2) for p in raw]
def nb_over(mean,line):
    p=1/1.3
    n=mean/.3
    term=p**n
    total=term
    for k in range(1,math.floor(line)+1):
        term*=((n+k-1)/k)*(1-p)
        total+=term
    return 1-total
def evaluate(raw,market,odds):
    post=.25*raw+.75*market
    return dict(raw=raw,market=market,post_shrink=post,edge=post-market,
                ev=post*dec(odds)-1,break_even=imp(odds),fair_decimal=1/post)

# Deliberately explicit subjective volume/rate assumptions grounded in retrieved
# Week 1 roles, historical rates, current game script and public forecast checks.
projections={
 'Taylor':dict(carries=19.5,yards_per_carry=4.4,rush_yards=19.5*4.4,targets=4.0,catch_rate=.75,receptions=4*.75),
 'Walker':dict(carries=20.5,yards_per_carry=4.5,rush_yards=20.5*4.5,targets=4.5,catch_rate=.72,receptions=4.5*.72),
 'Warren':dict(targets=6.4,catch_rate=.69,receptions=6.4*.69),
 'Rice':dict(targets=7.5,catch_rate=.68,receptions=7.5*.68),
 'Daniel Jones':dict(attempts=32,completion_rate=.64,completions=32*.64,yards_per_attempt=6.6,pass_yards=32*6.6,pass_TD=1.2,interceptions=.8,rush_yards=8),
 'Patrick Mahomes':dict(attempts=32,completion_rate=.66,completions=32*.66,yards_per_attempt=7.25,pass_yards=32*7.25,pass_TD=1.8,interceptions=.7,rush_yards=21),
}
wm=fair([-120,-110])
wr=fair([-130,-102])
walker=1-NormalDist(20.5,5.5).cdf(18.5)
warren=nb_over(projections['Warren']['receptions'],4.5)
out=dict(status='Provisional judgment-based projections; not calibrated betting edges',
 fetched='2026-09-19 13:10 ET',projections=projections,
 assumptions='Carries: continuity-corrected Normal SD 5.5 (sensitivity 4.5-6.5); receptions: NB variance 1.3*mean. Weight .25. Normal negligible negative mass at these parameters.',
 prices={'Walker':['bet365 published article',18.5,-120,-110],
         'Warren':['ParlayBuilder secondary FanDuel quote',4.5,-130,-102]},
 pricing={'Walker over':evaluate(walker,wm[0],-120),'Walker under':evaluate(1-walker,wm[1],-110),
          'Warren over':evaluate(warren,wr[0],-130),'Warren under':evaluate(1-warren,wr[1],-102)},
 sensitivity={
  'Walker':[dict(mean=m,sd=s,**evaluate(1-NormalDist(m,s).cdf(18.5),wm[0],-120)) for m in [19,20.5,22] for s in [4.5,5.5,6.5]],
  'Warren':[dict(mean=m,**evaluate(nb_over(m,4.5),wr[0],-130)) for m in [3.9,4.416,4.9]]},
 verdict='PASS both; Walker over lean is sensitive to mean/variance and does not cover offered juice at central assumptions. Warren neither side has central positive EV.')
assert abs(sum(wm)-1)<1e-10 and abs(sum(wr)-1)<1e-10
Path('matchup_2026_09_20_projections.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
