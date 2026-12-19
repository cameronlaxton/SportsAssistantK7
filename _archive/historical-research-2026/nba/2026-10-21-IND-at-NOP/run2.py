import sys; from pathlib import Path
E=Path(__file__).resolve().parent/'kb'/'nba_reasoning_engine'; sys.path.insert(0,str(E)); import nba_prop_projection as p
main=p.load_logs(E/'data/nba/2026-27'); hali=p.load_logs(E/'data/nba/hali-supplement')
def run(lab,L,pl,st,ln,o,u,**kw):
    r=p.project(L,pl,st,ln,o,u,**kw)
    print(f"{lab:28s} proj {r.mean:6.2f} sd {r.sd:5.2f} min {r.minutes:4.1f} | model O {r.p_model['over']:.3f} mkt O {r.p_market_fair['over']:.3f} gap {r.disagreement:.3f} | {r.lean:12s} edge {r.edge:.2%} EV {r.ev_per_unit:+.3f}")
    return r
HW="preseason ladder 16/18/20 min; first game since Achilles; no announced cap"
for m in (26,28,30,32,34):
    run(f"Hali PTS 19.5 DK @{m}",hali,"Haliburton","points",19.5,-106,-120,minutes=m,minutes_why=HW,spread=-3.5)
for m in (26,28,30,32,34):
    run(f"Hali PRA 31.5 DK @{m}",hali,"Haliburton","pra",31.5,-119,-110,minutes=m,minutes_why=HW,spread=-3.5)
for m in (28,32):
    run(f"Hali AST 8.5 DK @{m}",hali,"Haliburton","assists",8.5,-118,-112,minutes=m,minutes_why=HW,spread=-3.5)
r=run("Hali PTS 19.5 DK default",hali,"Haliburton","points",19.5,-106,-120,spread=-3.5); print("   ",r.minutes_basis, r.sd_basis)
for m in (20,22,25):
    run(f"Walker PTS 9.5 DK @{m}",main,"Jarace Walker","points",9.5,-110,-116,minutes=m,minutes_why="bench behind Oubre (RotoWire expected); preseason 28/20 then DNP x2",spread=-3.5)
for m in (20,22,25):
    run(f"Fears PTS 11.5 DK @{m}",main,"Jeremiah Fears","points",11.5,-104,-123,minutes=m,minutes_why="bench behind Murray (RotoWire expected); preseason 17-22 min",spread=3.5)
for m in (24,28,31):
    run(f"Zubac REB 10.5 DK @{m}",main,"Ivica Zubac","rebounds",10.5,-139,105,minutes=m,minutes_why="starter; preseason 18-21; 2025-26 30.1 MPG",spread=-3.5)
for m in (26,30):
    run(f"Murray REB 5.5 DK @{m}",main,"Dejounte Murray","rebounds",5.5,-141,107,minutes=m,minutes_why="toe contusion, DNP last 3 preseason; expected starter",spread=3.5)
