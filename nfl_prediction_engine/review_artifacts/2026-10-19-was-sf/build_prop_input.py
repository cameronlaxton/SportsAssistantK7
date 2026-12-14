"""Assemble prop_research.py input for WAS @ SF from captured logs and FanDuel quotes."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
logs = json.loads((HERE / 'game_logs.json').read_text())
AS_OF = '2026-10-19T16:30:00+00:00'
QUOTE_T = '2026-10-19T16:16:12+00:00'
FD = lambda note: dict(ref='FanDuel event 36160515 event-page JSON (captured)', kind='observed', as_of=QUOTE_T, note=note)
INJ = dict(ref='Official SF/WAS Week 6 injury reports (Sat. final designations), retrieved', kind='observed', as_of='2026-10-19T16:12:30+00:00')
PBP = lambda s: dict(ref=f'nflverse play_by_play_{s} (captured 2026-10-19, sha in ratings-source-manifest.json)', kind='derived',
                     as_of='2026-10-19T16:14:42+00:00', note='per-game sums from play-by-play; two-point plays excluded')
KICK = {2025: '2026-01-05T04:00:00+00:00'}

def games(name, team_by_season, role_fn):
    out = []
    for r in logs[name]['rows']:
        want = team_by_season.get(r['season'])
        if want is None or r['team'] != want:
            continue
        stats = {k: (int(r.get(k, 0)) if k in ('receptions', 'targets') else float(r.get(k, 0)))
                 for k in ('receptions', 'targets', 'receiving_yards', 'carries', 'rushing_yards', 'passing_attempts', 'passing_yards')}
        stats['team_pass_attempts'] = int(r['team_dropbacks'])  # dropbacks incl. sacks/scrambles; labelled in notes
        out.append(dict(game_id=r['game_id'], completed_at=f"{r['date']}T23:59:00+00:00", season=r['season'],
                        role=role_fn(r), stats=stats, evidence=PBP(r['season'])))
    return out

evans_ci = dict(name='SF WR Mike Evans availability', status='unconfirmed', detail='QUESTIONABLE; DNP Thu/Fri/Sat (ribs, Achilles)', evidence=INJ)
daniels_ci = dict(name='WAS QB Jayden Daniels starts', status='confirmed', detail='FP Thu/Fri/Sat, no designation', evidence=INJ)
reports = []

# 1. Jayden Daniels rushing yards
dg = games('J.Daniels', {2025: 'WAS', 2026: 'WAS'}, lambda r: 'WAS starting QB (Daniels)' if not (r['season'] == 2026 and r['week'] == 2) else 'WAS QB, injured mid-game')
reports.append(dict(player='Jayden Daniels', stat='rushing_yards', season=2026, current_role='WAS starting QB (Daniels)', as_of=AS_OF,
    thresholds=[30, 40, 50, 60], games=dg,
    offers=[dict(game_id='2026_06_WAS_SF', side='over', line=37.5, odds=-113, other_side_odds=-113, book='FanDuel', evidence=FD('Daniels rushing yds O/U 37.5 -113/-113')),
            dict(game_id='2026_06_WAS_SF', side='under', line=37.5, odds=-113, other_side_odds=-113, book='FanDuel', evidence=FD('same market, under side')),
            dict(game_id='2026_06_WAS_SF', side='over', line=39.5, odds=100, book='FanDuel', evidence=FD('alt 40+ at +100, one-sided'))],
    forecast=dict(mean=43.1, distribution='lognormal', sd=23.7, method='7.3 carries (mean of his last 10 WAS appearances, 2025-26) x 5.9 yd/carry (pooled 2025-26 rate excluding the single 104-yd game); lognormal SD 0.55 x mean (QB rushing, wider than the KBA 06 RB 0.50)',
                  evidence=[PBP(2025), PBP(2026)], model_status='baseline'),
    critical_inputs=[daniels_ci],
    analyst_view=dict(selection='Daniels rushing yards over 37.5', stance='lean',
        reason='Rushing is Daniels\' most stable production: 6 of his last 10 WAS appearances cleared 37.5, including one partial game, and he ran 8 times for 104 yards in his return in Week 5. Washington loses its lead back (Croskey-Merritt OUT), is a 7.5-point underdog and faces a zone-heavy SF defense (Sharp zone 84.3%), all of which raise dropback volume and scramble chances.',
        counterargument='The 104-yard game drives the recent average; his 2025 rate was 5.3 yd/carry, which projects to about 39. SF allows -0.16 EPA/rush (6th), and a team protecting a recently dislocated elbow may call fewer designed runs.',
        falsifier='Two or fewer QB carries in the first half, or Washington abandoning designed QB runs (all Daniels runs being scrambles) with a lead change to a pure dropback script.',
        evidence=[INJ, PBP(2026)], conditions=['Daniels active and starting (confirm at inactives, ~6:45 PM ET)'])))

# 2. Christian McCaffrey receptions, two Evans scenarios
cg = games('C.McCaffrey', {2025: 'SF', 2026: 'SF'}, lambda r: 'SF lead RB')
for label, mean in (('Evans active', 4.31), ('Evans out', 5.29)):
    reports.append(dict(player='Christian McCaffrey', stat='receptions', season=2026, current_role='SF lead RB', as_of=AS_OF,
        thresholds=[3, 4, 5, 6], games=cg,
        offers=[dict(game_id='2026_06_WAS_SF', side='under', line=4.5, odds=-102, other_side_odds=-130, book='FanDuel', evidence=FD('CMC receptions O/U 4.5 -130/-102')),
                dict(game_id='2026_06_WAS_SF', side='over', line=4.5, odds=-130, other_side_odds=-102, book='FanDuel', evidence=FD('CMC receptions over side'))],
        forecast=dict(mean=mean, distribution='negbin', sd=round((1.3 * mean) ** 0.5, 3),
            method=f'Scenario {label}: 2026 targets 5.0/g plus redistribution of vacated targets (Deebo OUT 5.0/g' + ('' if label == 'Evans active' else ' + Evans 6.8/g') + '): ASSUMPTION 50% to replacement WRs, 50% by remaining 2026 target shares -> ' + ('5.53' if label == 'Evans active' else '6.78') + ' targets x catch rate 0.78 (2025-26 pooled); negative binomial SD sqrt(1.3 x mean) per KBA 06',
            evidence=[PBP(2025), PBP(2026), INJ], model_status='baseline'),
        critical_inputs=[evans_ci],
        analyst_view=dict(selection=f'CMC receptions under 4.5 ({label})', stance='lean' if label == 'Evans active' else 'avoid',
            reason='In 2026 McCaffrey has 25 targets in 5 games (5.0/g) and 4 of 5 games at 4 or fewer catches; his 2025 role (7.6 targets/g) has not returned. The -130 over prices a larger receiving role than the 2026 sample shows.' if label == 'Evans active' else 'If Evans sits, Deebo is already out and the remaining target tree is Kittle, McCaffrey and depth receivers; the projection rises to about 5 catches and the under loses its case.',
            counterargument='Deebo Samuel is OUT and Evans is uncertain, so SF has fewer proven targets than in any 2026 game; 2025 CMC averaged 6.0 catches per game.',
            falsifier='McCaffrey running more routes from the slot/wide alignments or 3+ targets in the first quarter.',
            evidence=[INJ, PBP(2026)], conditions=[f'{label} (Mike Evans QUESTIONABLE; confirm at inactives)'])))

# 3. George Kittle receiving yards, two Evans scenarios
kg = games('G.Kittle', {2025: 'SF', 2026: 'SF'}, lambda r: 'SF TE1')
for label, tg in (('Evans active', 6.2), ('Evans out', 7.59)):
    mean = round(tg * 9.57, 1)
    reports.append(dict(player='George Kittle', stat='receiving_yards', season=2026, current_role='SF TE1', as_of=AS_OF,
        thresholds=[40, 50, 60, 70, 80], games=kg,
        offers=[dict(game_id='2026_06_WAS_SF', side='over', line=66.5, odds=-113, other_side_odds=-113, book='FanDuel', evidence=FD('Kittle rec yds O/U 66.5 -113/-113')),
                dict(game_id='2026_06_WAS_SF', side='under', line=66.5, odds=-113, other_side_odds=-113, book='FanDuel', evidence=FD('Kittle under side')),
                dict(game_id='2026_06_WAS_SF', side='over', line=59.5, odds=-158, book='FanDuel', evidence=FD('alt 60+ at -158, one-sided'))],
        forecast=dict(mean=mean, distribution='lognormal', sd=round(0.65 * mean, 1),
            method=f'Scenario {label}: {tg} targets (2026 5.6/g plus the same 50/50 redistribution of Deebo' + ('' if label == 'Evans active' else ' and Evans') + ' targets) x 9.57 yd/target (2026); lognormal SD 0.65 x mean per KBA 06',
            evidence=[PBP(2026), INJ], model_status='baseline'),
        critical_inputs=[evans_ci],
        analyst_view=dict(selection=f'Kittle receiving yards 66.5 ({label})', stance='watch',
            reason=('Projection about 59 sits below 66.5, yet 3 of 5 2026 games and 6 of the last 10 cleared 70; his 2026 results are bimodal (12, 24 vs 70-82), which a right-skewed lognormal misdescribes. No side.' if label == 'Evans active' else
                    'Without Evans and Deebo, Kittle is the clearest remaining target and Washington allows +0.05 EPA/pass (23rd), but the projection (about 73) still gives the over under 50% at 66.5 after the lognormal skew; the over thesis does not survive the distribution check.'),
            counterargument='Kittle\'s 2026 targets (5.6/g) are below his 2025 volume; SF may lean on McCaffrey and the run game as a 7.5-point favourite, and blowout scripts cut fourth-quarter passing.',
            falsifier='Kittle held in to block at a higher rate (fewer than 4 first-half targets) or SF running on early downs with a 14+ point lead.',
            evidence=[INJ, PBP(2026)], conditions=[f'{label} (confirm at inactives)'])))


# 4. Jayden Daniels passing yards
dpg = games('J.Daniels', {2025: 'WAS', 2026: 'WAS'}, lambda r: 'WAS starting QB (Daniels)' if not (r['season'] == 2026 and r['week'] == 2) else 'WAS QB, injured mid-game')
reports.append(dict(player='Jayden Daniels', stat='passing_yards', season=2026, current_role='WAS starting QB (Daniels)', as_of=AS_OF,
    thresholds=[150, 175, 200, 225, 250], games=dpg,
    offers=[dict(game_id='2026_06_WAS_SF', side='under', line=210.5, odds=-113, other_side_odds=-113, book='FanDuel', evidence=FD('Daniels passing yds O/U 210.5 -113/-113')),
            dict(game_id='2026_06_WAS_SF', side='over', line=210.5, odds=-113, other_side_odds=-113, book='FanDuel', evidence=FD('over side'))],
    forecast=dict(mean=190.5, distribution='normal', sd=65.0,
        method='29 attempts (2025-26 full-start average 27.6, raised for a 7.5-point-underdog script) x 6.57 yd/attempt (pooled 2025-26: 1,721 yd / 262 att); Normal SD 65 per KBA 06 (60-75 band)',
        evidence=[PBP(2025), PBP(2026), FD('spread SF -7.5')], model_status='baseline'),
    critical_inputs=[daniels_ci, dict(name='WAS WR Stefon Diggs availability', status='unconfirmed', detail='QUESTIONABLE (DNP/LP/LP), hamstring', evidence=INJ)],
    analyst_view=dict(selection='Daniels passing yards under 210.5', stance='lean',
        reason='Daniels cleared 210.5 in 3 of his last 9 full WAS starts (233, 231, 211); his 2026 full starts were 164 and 199. Washington runs (PROE -3.25), loses its lead back but adds QB runs rather than dropbacks, and both top receivers carry hamstring issues (Diggs QUESTIONABLE, McLaurin limited). Daniels\' rushing and scrambling divert yards from the passing line.',
        counterargument='A 7.5-point underdog script forces volume; SF has allowed passing efficiency in spots, and garbage-time yards against a prevent shell can push a 30+ attempt game past 210.',
        falsifier='Washington trailing by 14+ before halftime (volume script) or Diggs and McLaurin both active and running full route trees.',
        evidence=[INJ, PBP(2026)], conditions=['Daniels starts; lean strengthens if Diggs is inactive'])))

(HERE / 'prop_research_input.json').write_text(json.dumps(dict(reports=reports), indent=1))
print(len(reports), 'reports')
