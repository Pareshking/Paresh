import sys
S="/tmp/claude-0/s/023438141657/scratchpad"; R=S+"/w360"; sys.path.insert(0,R)
import pandas as pd, numpy as np, logging; logging.disable(50)
from collections import defaultdict
from src.loaders.nse_identity import isin_history, current_isins, auto_renames
from src.engine import index_universe as iu
px=pd.read_parquet(S+"/rel/nse_long_close.parquet"); cols=list(px.columns)
d=pd.read_parquet(S+"/s360/ann/nse_announcements.parquet",columns=["symbol","isin"]).drop_duplicates()
par={}
def find(x):
    par.setdefault(x,x)
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
def join(a,b): par[find(a)]=find(b)
for o,v in auto_renames().items(): join("S:"+o,"S:"+v["new_symbol"])
ok=lambda i: isinstance(i,str) and len(i)==12 and i.startswith("IN")
for s,i in isin_history()[["symbol","isin"]].itertuples(index=False):
    if ok(i): join("S:"+s,"I:"+i[:7])
for s,i in current_isins().items():
    if ok(i): join("S:"+s,"I:"+i[:7])
for s,i in d.itertuples(index=False):
    if ok(i): join("S:"+s,"I:"+i[:7])
    else: find("S:"+s)
comp=defaultdict(list)
for c in cols: comp[find("S:"+c)].append(c)
v=px.notna().to_numpy(); pos={c:i for i,c in enumerate(cols)}
n=0
for k,cs in comp.items():
    if len(cs)>1:
        o=int((v[:,[pos[c] for c in cs]].sum(1)>1).sum()); n+=1
        print(cs,"days with two priced:",o,[str(px[c].first_valid_index().date())+".."+str(px[c].last_valid_index().date()) for c in cs])
print(n)
print("-----")
iss=defaultdict(set)
for x in list(par):
    if x.startswith("I:"): iss[find(x)].add(x[2:])
mem=iu.index_history("nifty_500"); ever=iu.ever_members(mem)
full=pd.read_parquet(S+"/s360/ann/nse_announcements.parquet",columns=["symbol","isin","at"])
g=full.assign(i=full["isin"].str[:7]).groupby(["symbol","i"])["at"].agg(["min","max","size"]).reset_index()
for c in sorted(ever&set(cols)):
    k=find("S:"+c)
    sy=[x[2:] for x in par if x.startswith("S:") and find(x)==k]
    h=g[g.symbol.isin(sy)]
    if h.i.nunique()>1: print(c,sy,[f"{r.symbol}/{r.i} {r[2+1]:%y%m}-{r[3+1]:%y%m} n{r.size}" if False else (r.symbol,r.i,str(r.min)[:7],str(r.max)[:7]) for r in h.itertuples()] if False else h.assign(a=h["min"].dt.strftime("%Y-%m"),b=h["max"].dt.strftime("%Y-%m"))[["symbol","i","a","b","size"]].values.tolist())
no=[c for c in sorted(ever&set(cols)) if not len(g[g.symbol.isin([x[2:] for x in par if x.startswith("S:") and find(x)==find("S:"+c)])])]
print("members with no announcement at all",no)
