"""HISTORICAL DIAGNOSTIC (September 24, 2026) — not an eligible pricing path.

The Penix row prices an ASSUMED -110 quote ("odds UNVERIFIED") through devig, shrinkage,
EV and Kelly; an assumed price can only ever be diagnostic. Every row also uses a generic
lognormal/normal family and SD prior rather than game-log residuals, and continuous
P(over) without integer settlement. Kelly figures here are not staking guidance
(October 6 review, findings 1 and 6). New analyses use track_a_evaluator.evaluate(),
which marks an assumed or estimated price DIAGNOSTIC.
"""
from sim_toolkit import devig, prop_over, shrink_to_market, ev_per_unit, kelly
print("HISTORICAL DIAGNOSTIC (2026-09-24): not an eligible pricing path; see module docstring.\n")
P = [ # name, mean, line, over_odds, under_odds, dist, sd
 ("Bijan rush yds",   17.5*4.25, 78.5, -115,-115,"lognormal",0.50),
 ("Bijan rec yds",    44.0,      40.5, -115,-115,"lognormal",0.65),
 ("Love pass yds FD", 32*7.0,    226.5,-114,-114,"normal",65),
 ("Love pass yds b365",32*7.0,   232.5,-115,-115,"normal",65),
 ("Watson rec yds",   33*2.02,   62.5, -115,-115,"lognormal",0.65),
 ("Golden rec yds",   33*1.79,   51.5, -125,-105,"lognormal",0.65),
 ("Kraft rec yds",    25*1.59,   44.5, -115,-115,"lognormal",0.65),
 ("Penix pass yds (odds UNVERIFIED, -110 assumed)", 31*7.0, 207.5, -110,-110,"normal",65),
]
for n,mu,line,o,u,d,sd in P:
    s = sd*mu if d=="lognormal" else sd
    po = prop_over(mu,line,d,s); pm_o,pm_u = devig([o,u])
    for side,pmod,pmk,odds in (("OVER",po,pm_o,o),("UNDER",1-po,pm_u,u)):
        sh = shrink_to_market(pmod,pmk,0.30)
        if pmod>pmk:
            print(f"{n:48s} mean {mu:6.1f} line {line:6.1f} {side:5s} model {pmod:.3f} mkt {pmk:.3f} pre {100*(pmod-pmk):+.1f} post {100*(sh-pmk):+.1f} EV {ev_per_unit(sh,odds):+.3f} kelly {100*kelly(sh,odds):.2f}%")
