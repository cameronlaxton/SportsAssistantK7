"""Evaluate quarter/half specials for WAS @ SF from nflverse PBP 2025-26 (regular season).
Two estimates per market: (1) raw hit rate in the player's recent full games; (2) projection-scaled:
each historical game's period yards multiplied by (tonight's projection / player's sample mean per game),
so tonight's expected volume is used while keeping that game's within-game shape. Quarters 1-4 only;
halves = Q1+Q2 and Q3+Q4. Uncalibrated; one-sided prices cannot be devigged."""
import csv, gzip, json, numpy as np
from collections import defaultdict
from pathlib import Path
SRC = Path('/home/claude/kb/nfl_prediction_engine/team_profiles/2026/sources')
PURDY, DANIELS, CMC, KITTLE, EVANS = '00-0037834', '00-0039910', '00-0033280', '00-0033288', '00-0031408'
pass_y = defaultdict(lambda: np.zeros(4)); rush_y = defaultdict(lambda: np.zeros(4)); rec_y = defaultdict(lambda: np.zeros(4))
rec_n = defaultdict(lambda: np.zeros(4)); att = defaultdict(int); first = {}
games_of = defaultdict(set)
for f in ('nflverse-pbp-2025-2026-10-19.csv.gz', 'nflverse-pbp-2026-2026-10-19.csv.gz'):
    for r in csv.DictReader(gzip.open(SRC / f, 'rt')):
        if r['season_type'] != 'REG' or r['play_deleted'] == '1' or r['two_point_attempt'] == '1' or r['play_type'] not in ('pass', 'run'):
            continue
        q = int(r['qtr'])
        if q > 4: continue
        g = r['game_id']
        if r['pass_attempt'] == '1' and r['sack'] != '1' and r['passer_player_id']:
            k = (r['passer_player_id'], g); att[k] += 1; games_of[r['passer_player_id']].add(g)
            if k not in first: first[k] = (int(r['play_id']), r['complete_pass'] == '1')
            elif int(r['play_id']) < first[k][0]: first[k] = (int(r['play_id']), r['complete_pass'] == '1')
            if r['complete_pass'] == '1': pass_y[k][q - 1] += float(r['passing_yards'] or 0)
            if r['receiver_player_id'] and r['complete_pass'] == '1':
                kk = (r['receiver_player_id'], g); rec_y[kk][q - 1] += float(r['receiving_yards'] or 0); rec_n[kk][q - 1] += 1
            if r['receiver_player_id']: games_of[r['receiver_player_id']].add(g)
        if r['play_type'] == 'run' and r['rusher_player_id'] and r['qb_kneel'] != '1':
            kk = (r['rusher_player_id'], g); rush_y[kk][q - 1] += float(r['rushing_yards'] or 0); games_of[r['rusher_player_id']].add(g)
def qb_games(pid, minatt=15):  # full starts only
    return sorted(g for g in games_of[pid] if att[(pid, g)] >= minatt)
def last(gs, n): return sorted(gs, key=lambda g: (g[:4], int(g[5:7])))[-n:]
def evaluate(label, arrays, cond, proj=None, odds=None):
    arrs = [np.array(a) for a in arrays]
    raw = np.mean([cond(a) for a in arrs])
    out = dict(market=label, n=len(arrs), raw=round(float(raw), 3))
    if proj:
        mean = np.mean([a.sum() for a in arrs]); s = proj / mean
        out['scaled'] = round(float(np.mean([cond(a * s) for a in arrs])), 3); out['scale'] = round(s, 2)
    if odds:
        be = 100 / (odds + 100); out['break_even'] = round(be, 3)
        p = out.get('scaled', raw); out['ev_per_unit'] = round(p * (1 + odds / 100) - 1, 3)
    return out
res = []
pg = last(qb_games(PURDY), 16); dg = qb_games(DANIELS)
dg = [g for g in dg if g != '2026_02_WAS_DAL']
P = {g: pass_y[(PURDY, g)] for g in pg}; D = {g: pass_y[(DANIELS, g)] for g in dg}
res.append(evaluate('Purdy 100+ pass yds each half (+105)', P.values(), lambda a: a[:2].sum() >= 100 and a[2:].sum() >= 100, 228.7, 105))
res.append(evaluate('Purdy 30+ pass yds each quarter (+125)', P.values(), lambda a: (a >= 30).all(), 228.7, 125))
res.append(evaluate('Daniels 25+ pass yds each quarter (+140)', D.values(), lambda a: (a >= 25).all(), 190.5, 140))
# joint QB markets: independence of the two QBs' outcomes assumed (product of marginal probabilities)
p15 = evaluate('Purdy 15+ each quarter', P.values(), lambda a: (a >= 15).all(), 228.7)
d15 = evaluate('Daniels 15+ each quarter', D.values(), lambda a: (a >= 15).all(), 190.5)
j = p15['scaled'] * d15['scaled']
res.append(dict(market='Purdy & Daniels each 15+ pass yds each quarter (+115)', parts=[p15, d15], scaled=round(j, 3), break_even=round(100 / 215, 3), ev_per_unit=round(j * 2.15 - 1, 3)))
fc = [first[(PURDY, g)][1] for g in pg]; fd = [first[(DANIELS, g)][1] for g in dg]
pj = np.mean(fc) * np.mean(fd)
res.append(dict(market='Purdy and Daniels complete 1st pass attempt (-105)', purdy=f'{sum(fc)}/{len(fc)}', daniels=f'{sum(fd)}/{len(fd)}', scaled=round(float(pj), 3), break_even=round(105 / 205, 3), ev_per_unit=round(pj * (1 + 100 / 105) - 1, 3)))
# combined 500+: normal approx, SD 65 each, correlation 0.2 (assumption)
from scipy import stats
m = 228.7 + 190.5; sd = (65 ** 2 * 2 + 2 * 0.2 * 65 * 65) ** 0.5; pc = float(stats.norm.sf(499.5, m, sd))
res.append(dict(market='Purdy + Daniels combine 500+ pass yds (+155)', mean=m, sd=round(sd, 1), scaled=round(pc, 3), break_even=round(100 / 255, 3), ev_per_unit=round(pc * 2.55 - 1, 3)))
cg = last([g for g in games_of[CMC] if rush_y[(CMC, g)].sum() != 0 or True], 22)
res.append(evaluate('CMC 25+ rush yds each half (+150)', [rush_y[(CMC, g)] for g in cg], lambda a: a[:2].sum() >= 25 and a[2:].sum() >= 25, 54.5, 150))
res.append(evaluate('CMC 5+ rush yds each quarter (+145)', [rush_y[(CMC, g)] for g in cg], lambda a: (a >= 5).all(), 54.5, 145))
kg = last([g for g in games_of[KITTLE] if g[:4] in ('2025', '2026')], 16)
for lab, pr in (('Evans active', 59.7), ('Evans out', 73.1)):
    res.append(evaluate(f'Kittle 25+ rec yds each half (+150) [{lab}]', [rec_y[(KITTLE, g)] for g in kg], lambda a: a[:2].sum() >= 25 and a[2:].sum() >= 25, pr, 150))
eg = last(games_of[EVANS], 16)
res.append(evaluate('Evans 25+ rec yds each half (+130) [if active]', [rec_y[(EVANS, g)] for g in eg], lambda a: a[:2].sum() >= 25 and a[2:].sum() >= 25, 61.3, 130))
res.append(evaluate('Evans 1+ rec each quarter (+180) [if active]', [rec_n[(EVANS, g)] for g in eg], lambda a: (a >= 1).all(), None, 180))
Path('/home/claude/kb/nfl_prediction_engine/review_artifacts/2026-10-19-was-sf/specials_eval.json').write_text(json.dumps(res, indent=1, default=float))
for r in res: print(json.dumps(r, default=float))
print('games: purdy', len(pg), 'daniels', len(dg), 'cmc', len(cg), 'kittle', len(kg), 'evans', len(eg))
