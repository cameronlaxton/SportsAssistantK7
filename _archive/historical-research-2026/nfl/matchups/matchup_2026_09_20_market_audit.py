"""KBA formula audit: market inversion and hypothetical sensitivity, NOT a forecast."""
import json
import math
from statistics import NormalDist
from pathlib import Path

def implied(o):
    return -o / (100-o) if o < 0 else 100 / (100+o)

def decimal(o):
    return 1 + (100/-o if o < 0 else o/100)

def solve(f, target, lo, hi):
    increasing = f(hi) > f(lo)
    for _ in range(100):
        mid = (lo+hi)/2
        if (f(mid) < target) == increasing:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2

def devig(odds):
    raw = [implied(o) for o in odds]
    assert sum(raw) > 1
    k = solve(lambda x: sum(p**x for p in raw), 1, .05, 20)
    result = [p**k for p in raw]
    assert abs(sum(result)-1) < 1e-10
    return result

def reception_over(mean, line):
    # KBA 06: negative binomial with variance = 1.3 * mean.
    p = 1/1.3
    n = mean/.3
    term = p**n
    cdf = term
    for k in range(1, math.floor(line)+1):
        term *= (n+k-1)/k * (1-p)
        cdf += term
    return 1-cdf

def yard_over(mean, line, cv):
    sigma = math.sqrt(math.log(1+cv*cv))
    mu = math.log(mean)-sigma*sigma/2
    return 1-NormalDist(mu,sigma).cdf(math.log(line))

assert abs(devig([-110,-110])[0]-.5) < 1e-10
assert abs(implied(-110)-11/21) < 1e-10
assert abs(reception_over(3,.5)-(1-(1/1.3)**10)) < 1e-10

markets = [
    ('Rice receptions',4.5,-138,104,'rec'),
    ('Warren receptions',4.5,-130,-102,'rec'),
    ('Kelce receptions',3.5,-154,116,'rec'),
    ('Downs receptions',3.5,-172,128,'rec'),
    ('Allen receptions',3.5,-130,-102,'rec'),
    ('Pierce receptions',2.5,-172,128,'rec'),
    ('Taylor receptions',2.5,-136,102,'rec'),
    ('Walker receptions',3.5,130,-174,'rec'),
    ('Worthy receptions',3.5,106,-140,'rec'),
    ('Walker rushing yards',79.5,-114,-114,'rush'),
    ('Taylor rushing yards',86.5,-114,-114,'rush'),
    ('Rice receiving yards',51.5,-114,-114,'recv'),
]
out = {'status':'DIAGNOSTIC ONLY; no independent matchup forecast or approved bets',
       'retrieved_utc':'2026-09-19 approximately 16:50-16:59 UTC',
       'source':'https://parlaybuilder.ai/nfl/game/ind-kc',
       'source_caveat':'Secondary indicative prices, stale injury labels; confirm exact sportsbook offers.',
       'assumptions':'KBA NB variance 1.3*mean; rushing lognormal CV .50; receiving CV .65. These are generic priors, not calibrated player distributions.',
       'markets':[]}
for name,line,over,under,kind in markets:
    fair=devig([over,under])[0]
    f=(lambda m: reception_over(m,line)) if kind=='rec' else (lambda m: yard_over(m,line,.5 if kind=='rush' else .65))
    # Require BOTH +2pp vs devig market and positive EV at the offered price.
    minimum_post=max(fair+.02,implied(over))
    raw_needed=fair+(minimum_post-fair)/.25
    mean_market=solve(f,fair,.01,500)
    mean_needed=solve(f,raw_needed,.01,500) if raw_needed<1 else None
    out['markets'].append(dict(market=name,line=line,over=over,under=under,
        fair_over=fair,break_even=implied(over),market_implied_mean=mean_market,
        minimum_raw_probability_at_weight_025=raw_needed,
        minimum_mean_at_weight_025=mean_needed))

out['moneyline']={'odds_KC_IND':[-320,260],'power_fair':devig([-320,260]),
    'independent_probability':None,'post_shrink_edge':None,'verdict':'PASS'}
out['game_baseline']={'market_implied_KC_points':(46.5+6.5)/2,
    'market_implied_IND_points':(46.5-6.5)/2,
    'normal_win_probability_at_market_margin':1-NormalDist(6.5,13.5).cdf(0),
    'note':'Market-derived score centers, not independent projections. Generic continuous Normal is unsuitable for declaring an NFL key-number edge.'}
out['rice_sensitivity']=[]
fair=devig([-138,104])[0]
for mean in [4,5,6]:
    raw=reception_over(mean,4.5)
    post=.25*raw+.75*fair
    out['rice_sensitivity'].append(dict(hypothetical_mean=mean,raw=raw,
        market=fair,post=post,edge=post-fair,ev=post*decimal(-138)-1))
Path('matchup_2026_09_20_market_audit.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
