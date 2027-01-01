# Look-ahead test: rebuild the dropped half at three rank days from announcements and prices cut at that day's close; and do result days move more than others?
import sys,pickle; S="/tmp/claude-0/s/023438141657/scratchpad"; sys.path.insert(0,S+"/w360/scripts/research"); sys.path.insert(0,S+"/w360")
import numpy as np, pandas as pd, earnings_momentum as em
from pathlib import Path
g=em.Ground(S+"/s360/ann/nse_announcements.parquet",S+"/rel"); m=pickle.loads(Path(S+"/s360/out/months.pkl").read_bytes())
used=[(g.days[i],g.events["at"].iloc[e],g.events["r"].iloc[e]+1-i) for i,mem,ev,mv in m["rows"] for e in ev[ev>=0]]
print("results used",len(used),"told after the rank day's close:",sum(a>=d+pd.Timedelta(hours=15,minutes=30) for d,a,_ in used),"second close after the rank day:",sum(x>0 for *_,x in used))
full_px,full_ev,full_days=g.px,g.events,g.days
for n in (20,90,150,200):
    i,mem,ev,mv=m["rows"][n]; day=full_days[i]
    g.px=full_px.iloc[:i+1]; g.days=g.px.index
    e=full_ev[full_ev["at"]<day+pd.Timedelta(hours=15,minutes=30)]
    g.events=e; g.by={c:x.sort_values("quarter") for c,x in e.groupby("co")}; g.signals=[i]
    g.events=e; r=em.Months(g); d=r.dropped(lambda ev,mv,n:mv)[0]
    print(day.date(),"members",len(mem),"dropped then",len(d),"dropped in the test",len(m["drop"][n]),"same:",d==m["drop"][n])
g.px,g.events,g.days=full_px,full_ev,full_days
px=full_px.to_numpy(); n5=em.index_closes(full_days); col={c:j for j,c in enumerate(full_px.columns)}
with np.errstate(all="ignore"): a=np.abs((px[1:]/px[:-1]-1)-(n5[1:]/n5[:-1]-1)[:,None]); a=np.vstack([np.full(px.shape[1],np.nan),a])
seen=sorted({(mem[k],ev[k]) for i,mem,ev,mv in m["rows"] for k in np.flatnonzero(ev>=0)})
R=pd.DataFrame([(full_ev["at"].iloc[e].year,full_ev["r"].iloc[e],col[s]) for s,e in seen],columns=["y","r","c"]); R=R[R.r+10<len(px)]
f=lambda k: 100*np.mean(a[R.r+k,R.c]>.05)
for lab,t in (("2010-18",R.y<=2018),("2019-26",R.y>=2019)):
    print(lab,"of 100 results, moved over 5% against the index:",{f"{k:+d}":round(float(100*np.nanmean(a[R.r[t]+k,R.c[t]]>.05)),1) for k in (-10,-3,-2,-1,0,1,2,3,10)})
print({int(y):round(float(100*np.nanmean(a[R.r[R.y==y],R.c[R.y==y]]>.05)),1) for y in sorted(R.y.unique())})
print("same results apart from 2018-12 on by both readings:")
