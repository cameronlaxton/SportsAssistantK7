"""HISTORICAL DIAGNOSTIC (September 24, 2026) — not an eligible pricing path.

Kept as a record of an ad hoc analysis. Its patterns are superseded and must not be
copied into new work (October 6 review, finding 10):

* It prints a FAILED independent anchor, then blends the score centres 70-85% toward
  the market and re-checks. The second "pass" measures the blend, not a resolved input
  disagreement; the failure should have produced PASS pending an input fix.
* It adds a market-derived moneyline offset (normal_bias) and then shrinks again, so the
  nominal 30% model weight no longer describes the independent model's contribution.
* The ATL +7 branch uses an assumed PUSH7 constant and separate arithmetic that bypasses
  the shrinkage applied elsewhere; push handling belongs in one settlement distribution.

New analyses use track_a_evaluator.evaluate(), which anchors the independent projection,
prices one settlement distribution per wager and keeps diagnostics ineligible for staking.
"""
import numpy as np
from scipy import stats
from sim_toolkit import devig, kelly, shrink_to_market, market_anchor_check, prop_over, normal_game, ev_per_unit
print("HISTORICAL DIAGNOSTIC (2026-09-24): not an eligible pricing path; see module docstring.\n")
L_EPA_OFF, L_EPA_DEF = -0.037, -0.042   # SumerSports 32-team means, wk1-2
LPPG, PLAYS, HFA = 22.0, 60, 1.7        # PRIORS (UNVERIFIED league ppg); HFA split half each side
W_OFF, W_DEF = 0.25, 0.15               # 2-game data weight (rest -> prior)
# offense priors (relative to league EPA/play)
atl_off_prior = -0.045   # Penix: team 20.6 ppg in his 2025 starts (Covers) + ACL-return rust
atl_rush_rel = -0.18-(-0.09)
atl_off = atl_off_prior + W_OFF*0.45*atl_rush_rel      # Rush/Strand pass data discarded (QB change)
gb_off = W_OFF*(-0.21-L_EPA_OFF) + (1-W_OFF)*0.0 - 0.01  # Reed DNP adj
atl_def = W_DEF*(-0.14-L_EPA_DEF) + 0.01                 # Terrell IR
gb_def  = W_DEF*(-0.10-L_EPA_DEF)
atl_pts = LPPG + PLAYS*(atl_off+gb_def) - HFA/2
gb_pts  = LPPG + PLAYS*(gb_off+atl_def) + HFA/2
ind_m, ind_t = gb_pts-atl_pts, gb_pts+atl_pts
print(f"INDEPENDENT: GB {gb_pts:.1f} ATL {atl_pts:.1f} margin {ind_m:.1f} total {ind_t:.1f}")
MKT_M, MKT_T = 6.75, 44.25   # consensus -6.5/-7 ; 43.5/44.5
print("anchor independent:", market_anchor_check(ind_m, ind_t, -MKT_M, MKT_T))
out={}
for w_ind in (0.15,0.30):
    m = (1-w_ind)*MKT_M + w_ind*ind_m; t=(1-w_ind)*MKT_T + w_ind*ind_t
    out[w_ind]=(m,t)
    print(f"\nREANCHORED w_ind={w_ind}: margin {m:.2f} total {t:.2f} GB {(t+m)/2:.1f}-ATL {(t-m)/2:.1f}", market_anchor_check(m,t,-MKT_M,MKT_T)["passed"])
# markets
ml = {"FanDuel":(-270,220),"bet365":(-290,235),"BetMGM":(-275,230),"SBD-cons":(-286,230)}
for b,(g,a) in ml.items():
    pg,pa = devig([g,a]); print(f"ML {b}: GB {pg:.3f} ATL {pa:.3f}")
p_mkt_gb = np.mean([devig(list(v))[0] for v in ml.values()])
normal_bias = p_mkt_gb - stats.norm.cdf(MKT_M/13.5)   # key-number/normal-family bias
print(f"market GB win {p_mkt_gb:.3f}; normal(market margin) {stats.norm.cdf(MKT_M/13.5):.3f}; bias {normal_bias:+.3f}")
spread_mkts = {"ATL +6.5 -108 (SBD)":((-111,-108),6.5), "ATL +6.5 -120 (FD)":((-102,-120),6.5), "ATL +7 -140 (MGM)":((105,-140),7)}
tot_mkts = {"U44.5 -111 (SBD)":((-108,-111),44.5), "U43.5 -105 (FD)":((-115,-105),43.5), "U44.5 -105 (MGM)":((-130,-105),44.5)}
PUSH7=0.06  # UNVERIFIED key-number prior for margin==7
for w_ind,(m,t) in out.items():
    print(f"\n=== w_ind {w_ind} ===")
    pgb = stats.norm.cdf(m/13.5)+normal_bias
    for lbl,(ph,pa) in [("GB ML",(pgb,p_mkt_gb)),("ATL ML",(1-pgb,1-p_mkt_gb))]:
        s=shrink_to_market(ph,pa,0.30); print(f"{lbl}: model {ph:.3f} mkt {pa:.3f} pre {100*(ph-pa):+.1f} post {100*(s-pa):+.1f}")
    for lbl,(odds,line) in spread_mkts.items():
        pm = devig(list(odds))[1]
        if line==7:
            pw = stats.norm.cdf(6.5,m,13.5) - PUSH7/2; pl = 1-pw-PUSH7
            ev = pw*(100/140) - pl
            print(f"{lbl}: P(win) {pw:.3f} push {PUSH7} EV/unit {ev:+.3f}")
            continue
        pmod = stats.norm.cdf(line, m, 13.5)
        s=shrink_to_market(pmod,pm,0.30)
        print(f"{lbl}: model {pmod:.3f} mkt {pm:.3f} pre {100*(pmod-pm):+.1f} post {100*(s-pm):+.1f} EV {ev_per_unit(s,odds[1]):+.3f}")
    for lbl,(odds,line) in tot_mkts.items():
        pm = devig(list(odds))[1]; pmod = stats.norm.cdf(line,t,10.5); s=shrink_to_market(pmod,pm,0.30)
        print(f"{lbl}: model {pmod:.3f} mkt {pm:.3f} pre {100*(pmod-pm):+.1f} post {100*(s-pm):+.1f} EV {ev_per_unit(s,odds[1]):+.3f} kelly {100*kelly(s,odds[1]):.2f}%")
