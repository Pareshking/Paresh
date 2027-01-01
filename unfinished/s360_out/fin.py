import sys,pickle; S="/tmp/claude-0/s/023438141657/scratchpad"; sys.path.insert(0,S+"/w360/scripts/research"); sys.path.insert(0,S+"/w360")
import numpy as np, pandas as pd, earnings_momentum as em
from pathlib import Path
b=pickle.loads(Path(S+"/s360/out/beside.pkl").read_bytes()); print(list(b))
n5=pd.read_csv(S+"/w360/data/benchmarks.csv",parse_dates=["date"]).set_index("date")["nifty500"].dropna(); n=n5.loc[:"2026-11-30"]; n=n.groupby(n.index.year).last(); n=100*(n/n.shift(1)-1)
L,F,B=(b[k]["years"] for k in ("live rule","weaker half dropped (the test)","weaker half not bought, a holding stays"))
for y in range(2010,2027): print(f"| {y} | {L[y]:.1f} | {F[y]:.1f} | {F[y]-L[y]:+.1f} | {B[y]:.1f} | {n[y]:.1f} |")
print("years ahead: 2010-18",sum(F[y]>L[y] for y in range(2010,2019)),"2019-26",sum(F[y]>L[y] for y in range(2019,2027)),"buying", sum(B[y]>L[y] for y in range(2010,2019)),sum(B[y]>L[y] for y in range(2019,2027)))
res=pickle.loads(Path(S+"/s360/out/engine.pkl").read_bytes())
c={k:pd.Series(v["equity_curve"]).dropna() for k,v in res.items()}
for k in c: c[k].index=pd.DatetimeIndex(c[k].index)
m={k:v.groupby(v.index.to_period("M")).last().pct_change().dropna() for k,v in c.items()}
d=m["filter"]-m["live"]
for a,z in (("2010-01","2018-12"),("2019-01","2026-11"),("2010-01","2026-11")):
    x=d.loc[a:z]; print(a,z,"lead a month",round(100*x.mean(),3),"t",round(x.mean()/x.std()*np.sqrt(len(x)),2),"months ahead",round(100*(x>0).mean()))
for k in ("live rule","filter","filter, buying only"):
    print(k,{p:round(np.mean([b[f"review {e}"][k][p] for e in (0,4,8,12,16)]),2) for p in ("2010-18","2019-26","all","worst")})
print({e:[round(b[f"review {e}"][k]["worst"],1) for k in ("live rule","filter","filter, buying only")] for e in (0,4,8,12,16)})
g=em.Ground(S+"/s360/ann/nse_announcements.parquet",S+"/rel")
for s in ("MCX","ABBOTINDIA","BAYERCROP","NESTLEIND","WESTLIFE","HOTELEELA","SPICEJET"):
    e=g.by.get(g.co(s)); w=[str(em.rc.book_month(g.days[i])) for i in g.signals if s in g.members(i) and g.latest(s,i) is None]
    print(s,None if e is None else (len(e),str(e.quarter.min())[:10],str(e.quarter.max())[:10]),"months without",len(w),w[:1],w[-1:])
