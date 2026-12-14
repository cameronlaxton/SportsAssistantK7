import sys,json,hashlib,urllib.request
from pathlib import Path
from datetime import datetime,timezone
R=Path.cwd();E=R/'nfl_prediction_engine';O=E/'review_artifacts/2026-10-11-det-ari-sf-sea';sys.path.insert(0,str(E))
from prop_research import report_from_dict,render_report
from track_a_evaluator import Evidence,Quote,GameProjection,MarketLines,CriticalInput,DisagreementReview,evaluate,spread_model,total_model
from sports_sim import nfl_spread_cover_prob
now=datetime.now(timezone.utc)
for name in ['sea_props','det_props_final']:
 t=(O/(name+'.txt')).read_text(encoding='utf-8')
 for p in ['Jaxon Smith-Njigba','Sam LaPorta','Jahmyr Gibbs']:
  pattern='\n'+p+'\n'
  if pattern in t:
   i=t.index(pattern);print(t[i:i+420])
ledger=json.loads((O/'file_ledger.json').read_text())
for f in ledger['files']:assert hashlib.sha256((R/f['path']).read_bytes()).hexdigest()==f['sha256']
print('All eight decisive team-profile files unchanged.')
ratings_file=E/'team_profiles/2026/ratings/projections-2026-week5.json';rr=json.loads(ratings_file.read_text())
ledger['final_checked_at']=now.isoformat();ledger['ratings_sha256']=hashlib.sha256(ratings_file.read_bytes()).hexdigest();(O/'final_file_ledger.json').write_text(json.dumps(ledger,indent=2))
re=Evidence(str(ratings_file),'observed',datetime.fromisoformat(rr['built_at']),'Effective statistics: 2026 W1-4; mixed QB team ratings, not a Darnold-only or post-injury re-projection.')
qe=Evidence('https://agentbets.ai/odds/nfl/san-francisco-49ers-vs-seattle-seahawks/','observed',datetime(2026,10,11,20,0,tzinfo=timezone.utc),'Public aggregator Caesars snapshot; direct account execution not verified.')
de=Evidence('https://agentbets.ai/odds/nfl/detroit-lions-vs-arizona-cardinals/','observed',datetime(2026,10,11,20,0,tzinfo=timezone.utc),'Public aggregator DraftKings snapshot; direct account execution not verified.')
records=[]
for away in ['DET','SF']:
 g=next(g for g in rr['games'] if g['away']==away)
 projection=GameProjection(g['home'],g['away'],g['margin_home'],g['total'],g['venue'],g['hfa'],rr['sample_window'],rr['opponent_adjusted'],strength_prior=rr['strength_prior'])
 if away=='DET':
  q=Quote(g['game_id'],'total','Under',55.5,-112,-108,'DraftKings',de)
  model=total_model(g['total'],line=55.5,side='under',inputs=(re,),method='Unmodified released opponent-adjusted team ratings with default NFL total variance.')
  market=MarketLines(5.5,55.5,de)
  risks=(CriticalInput('Arizona OL injury effect on projection','unconfirmed','Official reports establish injuries; their effect is not quantified in the released baseline.'),CriticalInput('Arizona stadium roof status','unknown','Not used to claim weather advantage.'))
  review=DisagreementReview('The baseline is below the market total, but the large discrepancy is not established edge; both pass defenses are weak and current OL news has not been re-projected.','Same-book DraftKings over -108 and under -112 at 55.5 from the 4 PM EDT snapshot.','Weeks 1-4 and named 2025 strength prior remain intact; new Arizona OL situation remains a limitation.','Default continuous normal at a half-point cannot push; the total and margin anchor fail. No variance or shrink weight was tuned.',(re,de))
 else:
  q=Quote(g['game_id'],'spread','San Francisco 49ers',3,-105,-115,'Caesars',qe)
  model=spread_model(nfl_spread_cover_prob(g['margin_home'],-3,key_adjust=True,match_moments=True),side='away',line=3,inputs=(re,),method='Unmodified team-rating mean; moment-matched key-number distribution, explicitly uncalibrated.')
  market=MarketLines(-3,46.5,qe)
  risks=(CriticalInput('Darnold-specific projection reconciliation','unconfirmed','Official preview names Darnold and PBP confirms W3-W4 starts; released ratings metadata incorrectly lists Lock and uses mixed-QB team production.'),CriticalInput('Nick Bosa and Kyle Juszczyk absence adjustment','unconfirmed','Absences confirmed by official inactive list; released rating effect not separately quantified.'))
  review=DisagreementReview('The ratings see a near-even game while the market favors Seattle. The QB metadata mismatch and key-number heuristic prevent treating the discrepancy as validated value.','Same Caesars +3 -105 and Seattle -3 -115 at 4 PM EDT.','Darnold is the current starter; no ad hoc adjustment was applied to the mixed-QB baseline.','Push probability is retained at three and distribution moments match the independent mean; calibration is not established.',(re,qe))
 ev=evaluate(q,model,projection=projection,market_lines=market,critical_inputs=risks,disagreement_review=review,now=now)
 records.append(ev.to_record());print(away,ev.status,ev.pass_reasons,ev.diagnostic_reasons)
(O/'game_evaluations.json').write_text(json.dumps(records,indent=2,default=str))
data=json.loads((O/'research_input.json').read_text()); selected=[]
for d in data['reports']:
 key=(d['player'],d['stat'])
 if key not in [('Jahmyr Gibbs','rushing_yards'),('Jaxon Smith-Njigba','receptions'),('Sam LaPorta','receptions')]:continue
 if key[0]=='Jahmyr Gibbs':
  side,line,odds,book='under',90.5,-110,'DraftKings';meta=json.loads((O/'det_props_final.metadata.json').read_text());stance='recommend';reason='Arizona rush defense EPA rank 3 versus pass defense rank 30 supports Detroit leaning into passing. Gibbs can be productive through receiving without clearing 90 rushing yards.';counter='Current featured workload averages 20 carries and two of four 2026 games cleared this line; a lead and explosive rush can beat the under.';falsifier='Credible workload news implying roughly 25-plus carries, or a materially lower line, weakens this view.';d['thresholds']=[70,80,90,91,100]
 elif key[0]=='Jaxon Smith-Njigba':
  side,line,odds,book='over',7.5,125,'BetMGM';meta=json.loads((O/'sea_props.metadata.json').read_text());stance='lean';reason='36.52 percent team target share; SF has suppressed downfield completions, supporting receptions as a cleaner expression than 95.5 receiving yards.';counter='Slow run-first Seattle and only six targets last game; with Darnold full starts the current sample is only two games and eight catches hit once.';falsifier='A plan projecting fewer than roughly ten targets, role limitation, or a loss of the plus-money payout removes the appeal.'
 else:
  side,line,odds,book='over',4.5,-150,'BetMGM';meta=json.loads((O/'det_props_final.metadata.json').read_text());stance='watch';reason='20.13 percent team target share and favorable Arizona pass-defense matchup; five catches in three of four current-season games.';counter='Current price needs 60 percent to break even and 7.5 fewer expected Detroit pass attempts than last week would reduce catch opportunities; Amon-Ra and Gibbs compete for targets.';counter='Current price needs 60 percent to break even; last week had 52 Goff attempts, and Amon-Ra and Gibbs compete for targets.';falsifier='At the quoted -150 price, keep this below the first two props; a better price would merit reassessment.'
 pe={'ref':meta['url'],'kind':'observed','as_of':meta['retrieved_at'],'note':'Public listed book quote; retrieval time, not guaranteed bookmaker tick time; direct account quote not verified.'}
 d['as_of']=now.isoformat();d['offers']=[{'game_id':'2026_05_DET_ARI' if key[0]!='Jaxon Smith-Njigba' else '2026_05_SF_SEA','side':side,'line':line,'odds':odds,'book':book,'evidence':pe}]
 d['analyst_view']={'selection':f'{side} {line} {d["stat"]}','stance':stance,'reason':reason,'counterargument':counter,'falsifier':falsifier,'evidence':[pe],'conditions':['Prices are public-source snapshots. Historical hit rates are not forecast probabilities.']}
 selected.append(d)
(O/'selected_research_input.json').write_text(json.dumps({'reports':selected},indent=2))
res=[report_from_dict(d) for d in selected]
(O/'selected_research.json').write_text(json.dumps({'reports':res},indent=2))
(O/'selected_research.md').write_text('\n\n'.join(render_report(r) for r in res),encoding='utf-8')
print('Selected research and evaluator records saved.',now.isoformat())
