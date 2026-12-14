"""Yardage floors (model P10/P20) for WAS @ SF, 2026-10-19. Uncalibrated baseline projections.

Projection = opportunity x rate. Opportunity: 2026 per-game average with the player's 2026 team,
adjusted only by the stated redistribution rules. Rate: pooled over the player's last 10
appearances (2025-26, any team). Distributions per KBA 06: passing Normal SD 65; rushing
lognormal SD 0.50 x mean (QB 0.55); receiving lognormal SD 0.65 x mean.
Floors are model percentiles, not guarantees; historical P20 is descriptive only.
"""
import json, math
from pathlib import Path
import numpy as np
from scipy import stats
HERE = Path(__file__).resolve().parent
L = json.loads((HERE / 'game_logs.json').read_text())
FD = json.loads((HERE / 'market' / 'fd_markets_all.json').read_text())

def rows(name, team2026=None):
    """Rows for one player. With team2026, keep only the player id that has 2026 rows for that team (name collisions)."""
    r = L[name]['rows']
    if team2026:
        pids = {x['pid'] for x in r if x['season'] == 2026 and x['team'] == team2026}
        assert len(pids) == 1, (name, pids)
        r = [x for x in r if x['pid'] in pids]
    return r

def last10(r): return sorted(r, key=lambda x: (x['season'], x['week']))[-10:]
def g(x, k): return x.get(k, 0) or 0
def rate(r, num, den):
    n = sum(g(x, num) for x in r); d = sum(g(x, den) for x in r)
    return n / d if d else float('nan')
def s26(r, team, k):
    x = [y for y in r if y['season'] == 2026 and y['team'] == team]
    return sum(g(y, k) for y in x) / len(x), len(x)
def hist_p20(r, k):
    v = sorted(g(x, k) for x in last10(r)); return v[math.floor((len(v) - 1) * 0.2)], v
def pct(mean, dist, sd_mult=None, sd=None):
    if dist == 'normal':
        d = stats.norm(mean, sd)
    else:
        s = sd_mult * mean; s2 = math.log(1 + (s / mean) ** 2)
        d = stats.lognorm(s=math.sqrt(s2), scale=math.exp(math.log(mean) - s2 / 2))
    return d.ppf(0.10), d.ppf(0.20), d.ppf(0.50)
def line(market):
    for m in FD.values():
        if m['marketName'] == market:
            r = m['runners']; return r[0]['handicap'], r[0]['winRunnerOdds']['americanDisplayOdds']['americanOdds'], r[1]['winRunnerOdds']['americanDisplayOdds']['americanOdds']
    return None

out = []
def add(player, pos, stat, mean, dist, note, hist, market, sd_mult=None, sd=None, scenario=''):
    p10, p20, med = pct(mean, dist, sd_mult, sd)
    out.append(dict(player=player, pos=pos, stat=stat, scenario=scenario, mean=round(mean, 1), p10=round(p10), p20=round(p20),
                    median=round(med), hist_p20=hist[0], last10=hist[1], line=line(market) if market else None, inputs=note))

# --- SF passing volume and redistribution (Deebo OUT; Evans scenario) ---
SF_TGT = 137 / 5
SH = dict(Evans=24.82, Kittle=20.44, CMC=18.25, Juszczyk=4.38)
def sf_targets(evans_active):
    """Vacated targets (Deebo 5.0/g, plus Evans 6.8/g if out): ASSUMPTION half to depth WRs
    (Cooks/Watkins/Cowing equally), half by remaining 2026 target shares of all other players."""
    vac_share = 14.6 + (0 if evans_active else 24.82)
    vac = 5.0 + (0 if evans_active else 34 / 5)
    base = dict(Evans=34 / 5, Kittle=28 / 5, CMC=25 / 5, Juszczyk=6 / 5)
    t = {k: base[k] + 0.5 * vac * SH[k] / (100 - vac_share) for k in base if evans_active or k != 'Evans'}
    t['depth_wr_each'] = 0.5 * vac / 3
    return t

pr = rows('B.Purdy', 'SF'); pl = last10(pr)
ypa = rate(pl, 'passing_yards', 'passing_attempts'); att, _ = s26(pr, 'SF', 'passing_attempts')
# Evans-out: re-price Evans' 2026 targets at SF's non-Evans yards/target
ev = rows('M.Evans', 'SF'); ev26 = [x for x in ev if x['season'] == 2026 and x['team'] == 'SF']
ev_ypt = sum(g(x, 'receiving_yards') for x in ev26) / sum(g(x, 'targets') for x in ev26)
non_ev_ypt = (1196 - 326) / (137 - 34)
ypa_out = ypa - (34 / 141) * (ev_ypt - non_ev_ypt) * (141 / 137)
for sc, y in (('Evans active', ypa), ('Evans out', ypa_out)):
    add('Brock Purdy', 'QB', 'passing yds', att * y, 'normal', f'{att:.1f} att (2026) x {y:.2f} yd/att (last-10 pooled{", Evans targets re-priced at non-Evans 7.9 yd/tgt" if sc == "Evans out" else ""})',
        hist_p20(pr, 'passing_yards'), 'Brock Purdy - Passing Yds', sd=65, scenario=sc)
car, _ = s26(pr, 'SF', 'carries'); ypc = rate(pl, 'rushing_yards', 'carries')
add('Brock Purdy', 'QB', 'rushing yds', car * ypc, 'lognormal', f'{car:.1f} car x {ypc:.2f} ypc', hist_p20(pr, 'rushing_yards'), 'Brock Purdy - Rushing Yds', sd_mult=0.55)

dr = [x for x in rows('J.Daniels', 'WAS') if x['team'] == 'WAS']
add('Jayden Daniels', 'QB', 'passing yds', 29 * 6.57, 'normal', '29 att (dog script) x 6.57 yd/att (pooled 2025-26)', hist_p20(dr, 'passing_yards'), 'Jayden Daniels - Passing Yds', sd=65)
add('Jayden Daniels', 'QB', 'rushing yds', 7.3 * 5.9, 'lognormal', '7.3 car x 5.9 ypc (pooled 2025-26 excl. 104-yd game)', hist_p20(dr, 'rushing_yards'), 'Jayden Daniels - Rushing Yds', sd_mult=0.55)

# --- SF RBs ---
cr = rows('C.McCaffrey', 'SF'); cl = last10(cr)
c_car, _ = s26(cr, 'SF', 'carries'); c_ypc = rate(cl, 'rushing_yards', 'carries'); c_ypt = rate(cl, 'receiving_yards', 'targets')
add('Christian McCaffrey', 'RB', 'rushing yds', c_car * c_ypc, 'lognormal', f'{c_car:.1f} car x {c_ypc:.2f} ypc', hist_p20(cr, 'rushing_yards'), 'Christian McCaffrey - Rushing Yds', sd_mult=0.5)
for sc, ea in (('Evans active', True), ('Evans out', False)):
    t = sf_targets(ea)['CMC']
    add('Christian McCaffrey', 'RB', 'receiving yds', t * c_ypt, 'lognormal', f'{t:.2f} tgt x {c_ypt:.2f} yd/tgt', hist_p20(cr, 'receiving_yards'), 'Christian McCaffrey - Receiving Yds', sd_mult=0.65, scenario=sc)
br = rows('K.Black', 'SF'); b_car, _ = s26(br, 'SF', 'carries'); b_ypc = rate(br, 'rushing_yards', 'carries')
add('Kaelon Black', 'RB', 'rushing yds', b_car * b_ypc, 'lognormal', f'{b_car:.1f} car x {b_ypc:.2f} ypc (2026 only, rookie)', hist_p20(br, 'rushing_yards'), 'Kaelon Black - Rushing Yds', sd_mult=0.5)

# --- WAS RBs: Croskey-Merritt OUT. ASSUMPTION: team RB carries = 2026 avg x 0.85 (7.5-pt dog), split White 55 / Ekeler 30 / other 15 ---
was_rb = (67 + 29 + 12 + 7) / 5 * 0.85
wr_ = rows('R.White', 'WAS'); wl = last10(wr_); w_ypc = rate(wl, 'rushing_yards', 'carries'); w_ypt = rate(wl, 'receiving_yards', 'targets')
add('Rachaad White', 'RB', 'rushing yds', 0.55 * was_rb * w_ypc, 'lognormal', f'{0.55 * was_rb:.1f} car x {w_ypc:.2f} ypc', hist_p20(wr_, 'rushing_yards'), 'Rachaad White - Rushing Yds', sd_mult=0.5)
add('Rachaad White', 'RB', 'receiving yds', 3.0 * w_ypt, 'lognormal', f'3.0 tgt (2.5 + share of Croskey-Merritt 1.4) x {w_ypt:.2f} yd/tgt', hist_p20(wr_, 'receiving_yards'), 'Rachaad White - Receiving Yds', sd_mult=0.65)
er = rows('A.Ekeler', 'WAS'); e_ypc = rate(er, 'rushing_yards', 'carries'); e_ypt = rate(er, 'receiving_yards', 'targets')
add('Austin Ekeler', 'RB', 'rushing yds', 0.30 * was_rb * e_ypc, 'lognormal', f'{0.30 * was_rb:.1f} car x {e_ypc:.2f} ypc (4 games since 2025)', hist_p20(er, 'rushing_yards'), 'Austin Ekeler - Rushing Yds', sd_mult=0.5)
add('Austin Ekeler', 'RB', 'receiving yds', 2.0 * e_ypt, 'lognormal', f'2.0 tgt x {e_ypt:.2f} yd/tgt', hist_p20(er, 'receiving_yards'), 'Austin Ekeler - Receiving Yds', sd_mult=0.65)

# --- SF pass catchers ---
kr = rows('G.Kittle', 'SF'); k_ypt = rate(last10(kr), 'receiving_yards', 'targets')
for sc, ea in (('Evans active', True), ('Evans out', False)):
    t = sf_targets(ea)
    add('George Kittle', 'TE', 'receiving yds', t['Kittle'] * k_ypt, 'lognormal', f"{t['Kittle']:.2f} tgt x {k_ypt:.2f} yd/tgt", hist_p20(kr, 'receiving_yards'), 'George Kittle - Receiving Yds', sd_mult=0.65, scenario=sc)
ev_ypt10 = rate(last10(ev), 'receiving_yards', 'targets')
add('Mike Evans', 'WR', 'receiving yds', sf_targets(True)['Evans'] * ev_ypt10, 'lognormal', f"{sf_targets(True)['Evans']:.2f} tgt x {ev_ypt10:.2f} yd/tgt; only if active", hist_p20(ev, 'receiving_yards'), 'Mike Evans - Receiving Yds', sd_mult=0.65, scenario='if active')
cooks = rows('B.Cooks', 'SF'); ck_ypt = rate(last10(cooks), 'receiving_yards', 'targets')
for sc, ea in (('Evans active', True), ('Evans out', False)):
    t = 1.5 + sf_targets(ea)['depth_wr_each']
    add('Brandin Cooks', 'WR', 'receiving yds', t * ck_ypt, 'lognormal', f'{t:.2f} tgt (1.5 base + depth share) x {ck_ypt:.2f} yd/tgt; role uncertain, real zero risk', hist_p20(cooks, 'receiving_yards'), None, sd_mult=0.65, scenario=sc)

# --- WAS pass catchers (Diggs QUESTIONABLE; baseline assumes active) ---
for name, full, pos, tpg, mk in (('T.McLaurin', 'Terry McLaurin', 'WR', 26 / 4, 'Terry McLaurin - Receiving Yds'),
                                 ('S.Diggs', 'Stefon Diggs', 'WR', 31 / 4, 'Stefon Diggs - Receiving Yds'),
                                 ('A.Williams', 'Antonio Williams', 'WR', 22 / 5, 'Antonio Williams - Receiving Yds'),
                                 ('C.Okonkwo', 'Chig Okonkwo', 'TE', 13 / 3, 'Chigoziem Okonkwo - Receiving Yds'),
                                 ('D.Brown', 'Dyami Brown', 'WR', 15 / 5, None),
                                 ('T.Burks', 'Treylon Burks', 'WR', 11 / 4, None)):
    r = rows(name, 'WAS')
    y = rate(last10(r), 'receiving_yards', 'targets')
    add(full, pos, 'receiving yds', tpg * y, 'lognormal', f'{tpg:.2f} tgt (2026 WAS) x {y:.2f} yd/tgt', hist_p20(r, 'receiving_yards'), mk, sd_mult=0.65,
        scenario='Diggs active' if full != 'Stefon Diggs' else 'if active')
dg = rows('S.Diggs', 'WAS'); d26 = [x for x in dg if x['season'] == 2026]
d_y26 = sum(g(x,'receiving_yards') for x in d26) / sum(g(x,'targets') for x in d26)
add('Stefon Diggs', 'WR', 'receiving yds', 31 / 4 * d_y26, 'lognormal', f'7.75 tgt x {d_y26:.2f} yd/tgt (2026 WAS only, sensitivity)', hist_p20(dg, 'receiving_yards'), 'Stefon Diggs - Receiving Yds', sd_mult=0.65, scenario='2026 rate')
# McLaurin if Diggs out: half of Diggs' 7.75 targets spread by remaining shares (McLaurin 17.1 / 79.6 of the rest)
mr = rows('T.McLaurin', 'WAS'); my = rate(last10(mr), 'receiving_yards', 'targets'); bump = 0.5 * 7.75 * 17.11 / 79.61 + 0.5 * 7.75 / 3
add('Terry McLaurin', 'WR', 'receiving yds', (26 / 4 + bump) * my, 'lognormal', f'{26 / 4 + bump:.2f} tgt x {my:.2f} yd/tgt', hist_p20(mr, 'receiving_yards'), 'Terry McLaurin - Receiving Yds', sd_mult=0.65, scenario='Diggs out')

(HERE / 'yardage_floors.json').write_text(json.dumps(out, indent=1, default=str))
for o in out:
    print(f"{o['player']:20s} {o['pos']:3s} {o['stat']:14s} {o['scenario']:13s} mean {o['mean']:6.1f} P10 {o['p10']:4d} P20 {o['p20']:4d} med {o['median']:4d} | hist P20 {o['hist_p20']:5.0f} | line {o['line']} | {o['inputs']}")
