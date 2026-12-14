"""Track A game-market evaluation, WAS @ SF, 2026-10-19 (FanDuel quotes captured 16:16 UTC)."""
import json, sys
from datetime import datetime, timezone
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import sports_sim as ss
from track_a_evaluator import (CriticalInput, Evidence, GameProjection, MarketLines, Quote, Scenario,
                               Settlement, evaluate, spread_model, total_model)

NOW = datetime.now(timezone.utc)
SEEN = datetime(2026, 10, 19, 16, 16, 12, tzinfo=timezone.utc)
STATUS_SEEN = datetime(2026, 10, 19, 16, 12, 30, tzinfo=timezone.utc)
ratings_doc = json.loads((HERE.parents[1] / 'team_profiles/2026/ratings/ratings-2026-before-week6.json').read_text())
params = json.loads((HERE.parents[1] / 'team_profiles/2026/ratings/rating-params.json').read_text())['mapping']
scen = json.loads((HERE / 'ratings_scenarios.json').read_text())
r = ratings_doc['teams']
built = datetime.fromisoformat(ratings_doc['built_at'])
proj = ss.nfl_rating_projection(r['SF']['off'], r['SF']['def_'], r['WAS']['off'], r['WAS']['def_'],
                                points_per_epa=params['points_per_epa'], hfa=params['hfa'],
                                total_intercept=params['total_intercept'], total_per_epa=params['total_per_epa'])
fd = Evidence('FanDuel event 36160515 (sbapi event-page JSON), captured', 'observed', SEEN,
              'Spread WAS +7.5 -115 / SF -7.5 -105; Total 51.5 O -112 / U -108; ML WAS +320 / SF -405')
dk = Evidence('ESPN scoreboard API, DraftKings odds object', 'observed', SEEN, 'SF -7.5, O/U 51.5, SF ML -395')
ratings_ev = Evidence('team_profiles/2026/ratings/ratings-2026-before-week6.json', 'derived', built,
                      'opponent-adjusted ratings, 2026 weeks 1-5, 2025 prior')
inj = Evidence('official SF/WAS Week 6 injury reports (final Saturday designations, 2026-10-17)', 'observed', STATUS_SEEN)
wx = Evidence('NWS hourly forecast MTR/97,86 (updated 2026-10-19T09:37Z)', 'observed', STATUS_SEEN,
              '58-64F, NW 7-13 mph, 0-1% precipitation 5-8 PM PT')
evans = Evidence('49ers official report: Mike Evans QUESTIONABLE, DNP Thu/Fri/Sat (ribs, Achilles); FantasyPros 2026-10-18: game-time decision', 'observed', STATUS_SEEN)
gp = GameProjection('SF', 'WAS', proj['margin'], proj['total'], 'home', params['hfa'], ratings_doc['sample_window'],
                    opponent_adjusted=True, strength_prior=ratings_doc['strength_prior'])
ml = MarketLines(spread_home=-7.5, total=51.5, evidence=fd)
crit = (CriticalInput('SF starting QB Brock Purdy', 'confirmed', 'depth chart QB1; not on the Week 6 report', inj),
        CriticalInput('WAS starting QB Jayden Daniels', 'confirmed', 'FP Thu/Fri/Sat, no designation', inj),
        CriticalInput('Outdoor weather, Levi\'s Stadium', 'confirmed', '58-64F, wind 7-13 mph, no rain', wx))
evans_ci = CriticalInput('SF WR1 Mike Evans (24.8% target share)', 'unconfirmed', 'QUESTIONABLE, DNP all week', evans)

def spread(side, line, odds, other):
    base = ss.nfl_spread_cover_prob(proj['margin'], -7.5, key_adjust=False)
    alt = ss.nfl_spread_cover_prob(scen['no_wk4_was']['margin_home'], -7.5, key_adjust=False)
    def st(res):
        return Settlement(res['p_cover'], res['p_push'], res['p_loss']) if side == 'home' else Settlement(res['p_loss'], res['p_push'], res['p_cover'])
    scenarios = (Scenario('ratings as published (WAS Week 4 backup-QB plays included)', st(base)),
                 Scenario('WAS Week 4 offense excluded (Daniels starts)', st(alt)))
    m = spread_model(base, side=side, line=line, inputs=(ratings_ev,), method='team-ratings projection, normal margin SD 13.5',
                     scenarios=scenarios)
    q = Quote('2026_06_WAS_SF', 'spread', f"{'SF' if side == 'home' else 'WAS'} {line:+.1f}", line, odds, other, 'FanDuel', fd)
    return evaluate(q, m, critical_inputs=crit + (evans_ci,), projection=gp, market_lines=ml, shrink_weight=0.25, now=NOW)

def total(side, odds, other):
    alt_total = scen['no_wk4_was']['total']
    import scipy.stats as st
    def s(t):
        over = float(st.norm.sf(51.5, t, 10.5))
        return Settlement(over, 0, 1 - over) if side == 'over' else Settlement(1 - over, 0, over)
    m = total_model(proj['total'], line=51.5, side=side, inputs=(ratings_ev,), method='team-ratings total, normal SD 10.5',
                    scenarios=(Scenario('published ratings', s(proj['total'])), Scenario('WAS Week 4 offense excluded', s(alt_total))))
    q = Quote('2026_06_WAS_SF', 'total', f'{side.title()} 51.5', 51.5, odds, other, 'FanDuel', fd)
    return evaluate(q, m, critical_inputs=crit, projection=gp, market_lines=ml, shrink_weight=0.25, now=NOW)

results = {'SF -7.5': spread('home', -7.5, -105, -115), 'WAS +7.5': spread('away', 7.5, -115, -105),
           'Over 51.5': total('over', -112, -108), 'Under 51.5': total('under', -108, -112)}
out = {}
for k, e in results.items():
    n = e.numbers
    out[k] = dict(status=e.status, pass_reasons=e.pass_reasons, diagnostic=e.diagnostic_reasons, errors=e.errors,
                  p_model=n.get('p_model_given_settled'), p_fair=n.get('p_fair'), p_shrunk=n.get('p_shrunk_given_settled'),
                  edge=n.get('edge'), ev=n.get('ev_per_unit'), scenarios=e.scenarios)
    print('=====', k); print(e.to_brief())
out['projection'] = dict(margin_home=proj['margin'], total=proj['total'], points_home=proj['points_home'], points_away=proj['points_away'])
out['moneyline_reference'] = dict(model_p_sf=float(ss.nfl_spread_cover_prob(proj['margin'], 0.0, key_adjust=False)['p_cover']),
                                 fair_p_sf=float(ss.devig([-405, 320])[0]))
(HERE / 'game_evaluations.json').write_text(json.dumps(out, indent=2, default=str))
print(json.dumps(out['projection']), json.dumps(out['moneyline_reference']))
