import sys; S="/tmp/claude-0/s/023438141657/scratchpad/"; sys.path[:0]=[S+"x_onefile",S+"n500/s2w/main_mod"]
import json, pandas as pd, numpy as np
from src.core import config
import src.engine.pipeline
from src.loaders import nse_prices as npx, nse_adjusted as na, price_source as ps
import main_npx, main_na
D=S+"audit2/files_new/"
c=pd.read_parquet(D+"nse_closes.parquet").astype(float); c.index=pd.DatetimeIndex(c.index)
a=pd.read_parquet(S+"x_onefile/data/nse_prices/actions.parquet"); n=json.load(open(S+"x_onefile/data/nse_prices/notes.json"))
print("kinds",a.kind.value_counts().to_dict())
m,mr=main_npx.adjusted_close(c,a,list(c.columns),notes=n); b,br=npx.adjusted_close(c,a,list(c.columns),notes=n)
print("off==main two-year file:", m.equals(b), m.shape, b.shape)
print("payouts",br["payouts"]); print("demergers",len(br["demergers"]),br["demergers"])
det={}; b2,_=npx.adjusted_close(c,a,list(c.columns),notes=n,detail=det); print("detail path equal",b.equals(b2)); rep=det["repeats"]
store=pd.read_parquet(D+"screener_prices.parquet"); held=set(store.columns.get_level_values(0))
named={x[0] for x in br["payouts"]}|{x[0] for x in br["demergers"]}
_,_=0,0
# names of then asked beside names of today
ren=br["renames_landed"]; print("renamed and treated:",[(o,t,o in held,t in held) for o,t in ren.items() if t in named])
v=det["verdicts"]; same=v[v.verdict.isin(["applied","small, applied","demerger","rights","large dividend","date swapped"])].groupby(["symbol","session"]).filter(lambda g:len(g)>1)
print("two actions on one session:\n",same.sort_values(["symbol","session"]).to_string())
dv=v[(v.kind=="dividend")]; print(dv.to_string()[:3000])
