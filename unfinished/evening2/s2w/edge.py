import sys; S="/tmp/claude-0/s/023438141657/scratchpad/"; sys.path[:0]=[S+"x_onefile"]
import numpy as np, pandas as pd
import src.engine.pipeline
from src.loaders import nse_prices as npx, price_source as ps
from src.loaders.nse_bundle import classify_purpose
def fr(x,d0="2026-01-05"): return pd.DataFrame({"A":np.array(x,float)},index=pd.bdate_range(d0,periods=len(x)))
def ac(c,*r): return pd.DataFrame([{"symbol":"A","series":"EQ","ex_date":c.index[i],"purpose":t,"face_value":10.,**classify_purpose(t)} for i,t in r])
def go(name,raw,scr,acts,true):
    nse,rep=npx.adjusted_close(raw,acts,["A"]); nse.attrs.update(payouts=rep["payouts"],demergers=rep["demergers"])
    out,t=ps.as_the_backtest(scr,nse); m=out["A"].pct_change().round(4).tolist()[1:]; n=nse["A"].pct_change().round(4).tolist()[1:]
    print(name,"| ranking",m,"| long",n,"| holder's",true,"|",{k:v for k,v in t.items() if v})
r=fr([100,100,80,80,80]); go("payout 20",r,r.copy(),ac(r,(2,"Dividend - Rs 20 Per Share")),"0")
r=fr([100,100,42.5,42.5,42.5]); s=fr([50,50,42.5,42.5,42.5]); go("split 10->5 and Rs 15 (on the old share) one day",r,s,ac(r,(2,"Face Value Split From Rs 10 To Rs 5"),(2,"Dividend - Rs 15 Per Share")),"0")
r=fr([100,100,40,40,40]); go("split-off and Rs 15 one day",r,r.copy(),ac(r,(2,"Demerger"),(2,"Dividend - Rs 15 Per Share")),"~0")
r=fr([100,100,80,80,64,64]); go("two payouts of Rs 20 and 16, 2 days apart",r,r.copy(),ac(r,(2,"Dividend - Rs 20 Per Share"),(4,"Dividend - Rs 16 Per Share")),"0")
w=r.iloc[[0,1,5]]; go("the same, weekly stretch",r,w,ac(r,(2,"Dividend - Rs 20 Per Share"),(4,"Dividend - Rs 16 Per Share")),"0")
r=fr([100,100,80,80,64,64]); go("equal Rs 16 twice in 2 days",r,r.copy(),ac(r,(2,"Dividend - Rs 16 Per Share"),(4,"Dividend - Rs 16 Per Share")),"-0.04, 0")
r=fr([80,80,80]); go("payout on the first day",r,r.copy(),ac(r,(0,"Dividend - Rs 20 Per Share")),"0")
r=fr([100,100,80]); go("payout on the last day",r,r.copy(),ac(r,(2,"Dividend - Rs 20 Per Share")),"0")
