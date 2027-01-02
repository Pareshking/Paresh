import sys; S="/tmp/claude-0/s/023438141657/scratchpad/"; sys.path[:0]=[S+"x_onefile",S+"n500/s2w/main_mod"]
import json, subprocess, pandas as pd, numpy as np
import src.engine.pipeline
from src.loaders import nse_prices as npx
import main_npx
D=S+"audit2/files_new/"
c=pd.read_parquet(D+"nse_closes.parquet").astype(float); c.index=pd.DatetimeIndex(c.index)
a=pd.read_parquet(S+"x_onefile/data/nse_prices/actions.parquet"); n=json.load(open(S+"x_onefile/data/nse_prices/notes.json"))
mn=json.loads(subprocess.check_output(["git","-C",S+"x_onefile","show","4cc8dca9:data/nse_prices/notes.json"]))
m,mr=main_npx.adjusted_close(c,a,list(c.columns),notes=mn); b,br=npx.adjusted_close(c,a,list(c.columns),notes=n)
print("main notes vs branch notes, off:", m.equals(b)); d=(b/m-1).abs().max(); print(d[d>0].to_dict())
store=pd.read_parquet(D+"screener_prices.parquet")
for s in ("HEG","HEGAM"):
    x=store[s]["Close"].dropna(); print(s,len(x),x.index[0],x.index[-1],x.iloc[-1])
from src.engine import systems
from src.engine.membership import members_on
mem=systems.membership_for("750"); print({k:v for k,v in (mem.get("aliases") or {}).items() if "HEG" in k or "HEG" in str(v)})
