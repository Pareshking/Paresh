import sys; S="/tmp/claude-0/s/023438141657/scratchpad/"; sys.path[:0]=[S+"x_onefile"]
import pandas as pd, numpy as np
import src.engine.pipeline
from src.loaders import nse_adjusted as na
D=S+"audit2/files_new/"
a=pd.read_parquet(D+"nse_actions_pack.parquet"); a["ex_date"]=pd.to_datetime(a["ex_date"],errors="coerce")
d=na._dividends(a); d["date"]=pd.to_datetime(d["date"])
o=a[a.kind.isin(["split","bonus","consolidation","demerger","scheme","rights"])&a.ex_date.notna()]
k=o.groupby(["symbol","ex_date"]).agg(kinds=("kind",lambda x:"+".join(sorted(set(x)))),f=("price_factor","min")).reset_index().rename(columns={"ex_date":"date"})
m=d.merge(k,on=["symbol","date"]); print("same-day pairs",len(m))
p=pd.read_parquet(D+"nse_raw_pack.parquet",columns=["date","symbol","series","close"],filters=[("symbol","in",sorted(set(m.symbol)))]); p=p[p.series.isin(na.PRICE_SERIES)]; p["date"]=pd.to_datetime(p["date"]); p=p.drop_duplicates(["date","symbol"]).sort_values("date")
L=pd.read_parquet(D+"nse_long_close.parquet"); L.index=pd.DatetimeIndex(L.index)
for r in m.itertuples():
    q=p[p.symbol==r.symbol]; b,c=q[q.date<r.date],q[q.date>=r.date]
    if len(b) and len(c):
        P,C=b.close.iloc[-1],c.close.iloc[0]; y=r.amount/P
        if y>=.10:
            x=L[r.symbol].dropna() if r.symbol in L else None
            mv=None if x is None else round(float(x[x.index>=r.date].iloc[0]/x[x.index<r.date].iloc[-1]-1),4)
            print(r.symbol,r.date.date(),r.kinds,"factor",r.f,"P",P,"C",C,"D",r.amount,f"y={y:.2f}","long file's move",mv)
