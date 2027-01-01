import sys
S="/tmp/claude-0/s/023438141657/scratchpad"; R=S+"/w360"; sys.path.insert(0,R)
import pandas as pd, numpy as np, logging, warnings; logging.disable(50); warnings.filterwarnings("ignore")
from collections import defaultdict
from src.loaders import results_told as rt
from src.loaders.nse_identity import isin_history, current_isins, auto_renames
from src.engine import index_universe as iu, rebalance_calendar as rc
from src.engine.membership import members_on
px=pd.read_parquet(S+"/rel/nse_long_close.parquet"); px.index=pd.DatetimeIndex(px.index); days=px.index
d=pd.read_parquet(S+"/s360/ann/nse_announcements.parquet",columns=["symbol","isin","at","type","text"])
par={}
def find(x):
    par.setdefault(x,x)
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
def join(a,b): par[find(a)]=find(b)
ok=lambda i: isinstance(i,str) and len(i)==12 and i.startswith("IN")
for o,v in auto_renames().items(): join("S:"+o,"S:"+v["new_symbol"])
for s,i in list(isin_history()[["symbol","isin"]].itertuples(index=False))+list(current_isins().items())+list(d[["symbol","isin"]].drop_duplicates().itertuples(index=False)):
    if ok(i): join("S:"+s,"I:"+i[:7])
WILL=r"publish.{0,40}audited|audited.{0,60}(?:will|would|shall|to) be (?:published|submitted|declared|announced)|will (?:publish|submit|declare|announce|be )|would (?:publish|submit|declare|announce|be )|shall (?:publish|submit|declare)|proposes? to|intend|opted|expected to"
old=d[d["at"]<"2019-07-01"]
t=rt.told(old).join(old[["type","text"]])
k=(t["type"].str.contains("publish",case=False))|t["text"].str.contains(WILL,case=False,regex=True)
print("left out as intentions",k.sum(), t[k].groupby(t["at"].dt.year).size().to_dict())
for r in t[k&~t["type"].str.contains("publish",case=False)].sample(20,random_state=2).itertuples(): print("  X",r.symbol,r.at,"|",r.type[:30],"|",r.text[:220])
t=t[~k&~t.plain].copy()
last=(t["at"]-pd.Timedelta(days=1)).dt.to_period("Q").dt.start_time-pd.Timedelta(days=1)
t["quarter"]=t["of"].where(t["of"].notna()&t["of"].dt.is_quarter_end,last)
t=t[(t["at"]>t["quarter"])&(t["at"]-t["quarter"]<pd.Timedelta(days=365))]
t["co"]=[find("S:"+s) for s in t.symbol]
e1=t.sort_values("at").drop_duplicates(["co","quarter"])[["co","quarter","at"]]
r=pd.read_csv(R+"/data/results_told.csv",keep_default_na=False,dtype=str)
r=pd.DataFrame({"co":[find("S:"+s) for s in r.symbol],"quarter":pd.PeriodIndex(r.quarter,freq="M").end_time.normalize(),"at":pd.to_datetime(r.told)}).sort_values("at").drop_duplicates(["co","quarter"])
e=pd.concat([e1[e1.quarter<"2018-12-31"],r[r.quarter>="2018-12-31"]])
e["lag"]=(e["at"]-e.quarter).dt.days
print(e.groupby(e.quarter.dt.year)["lag"].describe(percentiles=[.05,.5,.95]).round(0).to_string())
mem=iu.index_history("nifty_500")
sig=rc.signal_positions(days,300,rc.THROUGHOUT)
E=e.assign(R=rt.answered(e["at"],days)).dropna(subset=["R"]); pos=pd.Series(range(len(days)),index=days)
E["r"]=E.R.map(pos)
rows=[]; byco={c:g for c,g in E.groupby("co")}
missing=defaultdict(int)
for i in sig:
    day=days[i]
    if day<pd.Timestamp("2009-12-01") or day>pd.Timestamp("2026-11-29"): continue
    md=rc.member_day(day,rc.THROUGHOUT); ms=members_on(mem,md.date(),canonical=True)
    n=0;fresh=0
    for s in ms:
        g=byco.get(find("S:"+s))
        if g is None: missing[s]+=1; continue
        g=g[g.r+1<=i]
        if not len(g): missing[s]+=1; continue
        q=g.quarter.max()
        if day<=q+pd.DateOffset(months=6): n+=1
        else: missing[s]+=1
        last_q=(day-pd.Timedelta(days=1)).to_period("Q").start_time-pd.Timedelta(days=1)
    rows.append((day,len(ms),n))
c=pd.DataFrame(rows,columns=["day","members","known"]); c["y"]=(c.day+pd.Timedelta(days=3)).dt.year
print(c.groupby("y")[["members","known"]].sum().assign(share=lambda x:(100*x.known/x.members).round(1)).to_string())
print(c[c.y<=2012].assign(p=lambda x:(100*x.known/x.members).round(0))[["day","p"]].to_string())
print(sorted(missing.items(),key=lambda x:-x[1])[:60])
e.to_pickle(S+"/s360/out/e_try1.pkl")
