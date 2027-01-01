import sys, json, re
S="/tmp/claude-0/s/023438141657/scratchpad"; R=S+"/w360"; sys.path.insert(0,R)
import numpy as np, pandas as pd, logging, warnings
logging.disable(logging.ERROR); warnings.filterwarnings("ignore")
from src.loaders import results_told as rt
from src.loaders.nse_identity import auto_renames, isin_history, current_isins
from src.engine import index_universe as iu
from src.engine.membership import members_on
px=pd.read_parquet(S+"/rel/nse_long_close.parquet"); px.index=pd.DatetimeIndex(px.index)
mem=iu.index_history("nifty_500")
ever=iu.ever_members(mem); cols=[c for c in px.columns if c in ever]; print("columns priced",len(cols),"ever",len(ever), "ever unpriced", sorted(ever-set(px.columns))[:20])
d=pd.read_parquet(S+"/s360/ann/nse_announcements.parquet")
al={o:v["new_symbol"] for o,v in auto_renames().items()}
def canon(s):
    seen=set()
    while s in al and s not in seen: seen.add(s); s=al[s]
    return s
syms=pd.Series(d.symbol.unique()); m={s:(s if s in px.columns and s not in al else canon(s)) for s in syms}
d["col"]=d.symbol.map(m)
a=set(d["col"])&set(cols); print("member columns with any announcement",len(a),"without:",sorted(set(cols)-a))
ih=isin_history(); print(ih.head(2))
d.to_parquet(S+"/s360/out/ann_col.parquet")
