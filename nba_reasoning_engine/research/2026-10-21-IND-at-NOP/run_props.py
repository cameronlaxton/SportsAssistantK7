import sys, json
from pathlib import Path
E=Path(__file__).resolve().parent/'kb'/'nba_reasoning_engine'
sys.path.insert(0,str(E)); import nba_prop_projection as p
main=p.load_logs(E/'data/nba/2026-27'); hali=p.load_logs(E/'data/nba/hali-supplement')
HW="first game since Achilles; preseason 18.1 MPG (3 GP); no announced cap found"
SR="Siakam 2024-25 with Haliburton/2025-26 without (NBA Stats logs)"
NR="Nembhard 2024-25 with Haliburton/2025-26 without (NBA Stats logs)"
C=[ # label, logs, player, stat, line, over, under, book, kwargs
("Hali AST 8.5 @30m",hali,"Haliburton","assists",8.5,-118,-112,"DK",dict(minutes=30,minutes_why=HW,spread=-3.5)),
("Hali AST 8.5 @26m",hali,"Haliburton","assists",8.5,-118,-112,"DK",dict(minutes=26,minutes_why=HW,spread=-3.5)),
("Hali AST 8.5 @33m",hali,"Haliburton","assists",8.5,-118,-112,"DK",dict(minutes=33,minutes_why="2024-25 full-role 33.6 MPG",spread=-3.5)),
("Hali PTS 19.5 @30m",hali,"Haliburton","points",19.5,-106,-120,"DK",dict(minutes=30,minutes_why=HW,spread=-3.5)),
("Hali PTS 18.5 FD @30m",hali,"Haliburton","points",18.5,-120,-110,"FD",dict(minutes=30,minutes_why=HW,spread=-3.5)),
("Hali 3PM 2.5 @30m",hali,"Haliburton","threes",2.5,-158,119,"DK",dict(minutes=30,minutes_why=HW,spread=-3.5)),
("Hali PRA 31.5 @30m",hali,"Haliburton","pra",31.5,-119,-110,"DK",dict(minutes=30,minutes_why=HW,spread=-3.5)),
("Hali PRA 31.5 @26m",hali,"Haliburton","pra",31.5,-119,-110,"DK",dict(minutes=26,minutes_why=HW,spread=-3.5)),
("Siakam PTS 20.5 raw",main,"Pascal Siakam","points",20.5,-107,-119,"DK",dict(spread=-3.5)),
("Siakam PTS 20.5 role",main,"Pascal Siakam","points",20.5,-107,-119,"DK",dict(context=0.858,context_why=SR,spread=-3.5)),
("Siakam PTS 20.5 half",main,"Pascal Siakam","points",20.5,-107,-119,"DK",dict(context=0.93,context_why="half of "+SR+"; Nesmith/McConnell out",spread=-3.5)),
("Siakam REB 6.5 role",main,"Pascal Siakam","rebounds",6.5,109,-144,"DK",dict(context=1.062,context_why=SR,spread=-3.5)),
("Siakam PRA 30.5 role",main,"Pascal Siakam","pra",30.5,-110,-119,"DK",dict(context=0.90,context_why="PRA-weighted "+SR,spread=-3.5)),
("Nembhard AST 6.5 raw",main,"Andrew Nembhard","assists",6.5,117,-154,"DK",dict(spread=-3.5)),
("Nembhard AST 6.5 role",main,"Andrew Nembhard","assists",6.5,117,-154,"DK",dict(context=0.708,context_why=NR,spread=-3.5)),
("Nembhard AST 6.5 mid",main,"Andrew Nembhard","assists",6.5,117,-154,"DK",dict(context=0.85,context_why="midpoint of "+NR+"; McConnell out, B.Smith doubtful",spread=-3.5)),
("Nembhard PTS 13.5 role",main,"Andrew Nembhard","points",13.5,-120,-104,"DK",dict(context=0.642,context_why=NR,spread=-3.5)),
("Nembhard PTS 13.5 mid",main,"Andrew Nembhard","points",13.5,-120,-104,"DK",dict(context=0.82,context_why="midpoint of "+NR+"; Nesmith out",spread=-3.5)),
("Zubac REB 10.5",main,"Ivica Zubac","rebounds",10.5,-139,105,"DK",dict(spread=-3.5)),
("Zubac REB 11.5 FD",main,"Ivica Zubac","rebounds",11.5,104,-136,"FD",dict(spread=-3.5)),
("Zubac REB 10.5 ctx",main,"Ivica Zubac","rebounds",10.5,-139,105,"DK",dict(context=1.05,context_why="NOP opp ORB% 32.6 (28/30) 2025-26: more misses/long boards vs weak glass",spread=-3.5)),
("Zubac PTS 14.5",main,"Ivica Zubac","points",14.5,-117,-109,"DK",dict(spread=-3.5)),
("Oubre PTS 12.5",main,"Kelly Oubre","points",12.5,-109,-120,"DK",dict(spread=-3.5)),
("Walker PTS 9.5",main,"Jarace Walker","points",9.5,-110,-116,"DK",dict(spread=-3.5)),
("Toppin PTS 10.5",main,"Obi Toppin","points",10.5,-127,-101,"DK",dict(spread=-3.5)),
("Zion PTS 21.5",main,"Zion Williamson","points",21.5,-105,-118,"DK",dict(spread=3.5)),
("Zion PTS 20.5 FD",main,"Zion Williamson","points",20.5,-128,-104,"FD",dict(spread=3.5)),
("Zion REB 5.5",main,"Zion Williamson","rebounds",5.5,-127,-105,"DK",dict(spread=3.5)),
("Murphy PTS 19.5",main,"Trey Murphy","points",19.5,-113,-114,"DK",dict(spread=3.5)),
("Murphy 3PM 2.5",main,"Trey Murphy","threes",2.5,-165,125,"DK",dict(spread=3.5)),
("Murray PTS 16.5 @26",main,"Dejounte Murray","points",16.5,-109,-117,"DK",dict(minutes=26,minutes_why="toe contusion, sat last 3 preseason games; SI projects 22",spread=3.5)),
("Murray AST 6.5 @26",main,"Dejounte Murray","assists",6.5,-122,-111,"DK",dict(minutes=26,minutes_why="toe contusion, sat last 3 preseason games; SI projects 22",spread=3.5)),
("Murray AST 6.5 @30",main,"Dejounte Murray","assists",6.5,-122,-111,"DK",dict(minutes=30,minutes_why="expected starter (RotoWire), full role",spread=3.5)),
("Murray REB 5.5 @26",main,"Dejounte Murray","rebounds",5.5,-141,107,"DK",dict(minutes=26,minutes_why="toe contusion, sat last 3 preseason games",spread=3.5)),
("Missi REB 7.5",main,"Yves Missi","rebounds",7.5,104,-134,"DK",dict(spread=3.5)),
("Missi REB 7.5 @26",main,"Yves Missi","rebounds",7.5,104,-134,"DK",dict(minutes=26,minutes_why="expected starter (RotoWire); SI projects 26",spread=3.5)),
("HJones PTS 8.5",main,"Herbert Jones","points",8.5,-101,-126,"DK",dict(spread=3.5)),
("Fears PTS 11.5",main,"Jeremiah Fears","points",11.5,-104,-123,"DK",dict(spread=3.5)),
("Fears PTS 11.5 @25",main,"Jeremiah Fears","points",11.5,-104,-123,"DK",dict(minutes=25,minutes_why="bench behind Murray (RotoWire expected lineup)",spread=3.5)),
("Mathurin PTS 13.5",main,"Bennedict Mathurin","points",13.5,-107,-119,"DK",dict(spread=3.5)),
("Mathurin PTS 13.5 @21",main,"Bennedict Mathurin","points",13.5,-107,-119,"DK",dict(minutes=21,minutes_why="bench (RotoWire); preseason 16.9 MPG; SI projects 16",spread=3.5)),
("Bey PTS 10.5 HR @20",main,"Saddiq Bey","points",10.5,-115,-115,"HardRock",dict(minutes=20,minutes_why="bench (RotoWire); preseason 17.8 MPG; SI projects 18",spread=3.5)),
]
out=[]
for lab,L,pl,st,ln,o,u,bk,kw in C:
    try: r=p.project(L,pl,st,ln,o,u,**kw)
    except p.ProjectionError as e: print(lab,"ERR",e); continue
    out.append(dict(label=lab,book=bk,proj=round(r.mean,2),sd=round(r.sd,2),dist=r.dist,mins=round(r.minutes,1),
      p_over=round(r.p_model['over'],3),fair_over=round(r.p_market_fair['over'],3),gap=round(r.disagreement,3),
      side=r.best_side,edge=round(r.edge,4),ev=round(r.ev_per_unit,3),lean=r.lean,warn=[w[:70] for w in r.warnings]))
    print(f"{lab:24s} {bk:8s} proj {r.mean:6.2f} sd {r.sd:5.2f} {r.dist:7s} min {r.minutes:4.1f} | model O {r.p_model['over']:.3f} mkt O {r.p_market_fair['over']:.3f} gap {r.disagreement:.3f} | {r.lean:12s} edge {r.edge:.2%} EV {r.ev_per_unit:+.3f}")
json.dump(out,open(Path(__file__).parent/'prop_results.json','w'),indent=1)
