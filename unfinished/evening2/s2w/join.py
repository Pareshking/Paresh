import sys; W="/tmp/claude-0/s/023438141657/scratchpad/x_onefile"; sys.path[:0]=[W]
import pandas as pd, numpy as np, json
from pathlib import Path
from src.loaders import price_history as ph
from src.engine import early_history as eh
S="/tmp/claude-0/s/023438141657/scratchpad/"
got=ph.read(Path(S+"p7bt_work/one_new/nse_history_close.parquet")); f,meta,rev=got
print(rev, f.metadata.num_row_groups, f.metadata.num_rows, {k:(v if not isinstance(v,(dict,list)) else len(v)) for k,v in meta["report"]["history"].items()})
h=meta["report"]["history"]; print("no scale",h["no_session_to_scale_by"]); print("gap",h["scaled_across_a_gap"]); print("two cols",h["one_company_in_two_columns"]); print(h["the_two_files_in_2008_and_2009"])
late=ph.from_split(got); before=ph.until_2009(got)
long=pd.read_parquet(S+"audit2/files_new/nse_long_close.parquet"); long.index=pd.DatetimeIndex(long.index)
c=long.columns.intersection(late.columns); i=long.index.intersection(late.index)
a,b=long.loc[i,c],late.loc[i,c]; print("late vs published long",a.shape, late.shape, long.shape, "cols only long",list(set(long.columns)-set(late.columns))[:5]); r=(b/a-1).abs().max(); print("differ:",r[r>1e-5].sort_values(ascending=False).head(12).to_dict())
extra=(b.notna()&a.isna()).sum(); print("late has, long lacks:",int(extra.sum()), extra[extra>0].sort_values(ascending=False).head(8).to_dict())
one=pd.concat([before[before.index<ph.SPLIT],late]) if False else None
full=f.read().to_pandas(); full.index=pd.DatetimeIndex(full.index)
for d0 in ("2008-01-01","2010-01-01"):
    d0=pd.Timestamp(d0); out=[]
    for s in full.columns:
        x=full[s].dropna(); p,q=x[x.index<d0],x[x.index>=d0]
        if len(p) and len(q): out.append((s,p.index[-1].date(),q.index[0].date(),float(q.iloc[0]/p.iloc[-1]),(q.index[0]-p.index[-1]).days))
    o=pd.DataFrame(out,columns=["s","last","first","move","gap"]); near=o[o.gap<=15]
    print(d0.date(),len(o),"near",len(near),"move over 20%:",near[(near.move-1).abs()>.2].to_dict("records"),"\n far gaps with move",o[o.gap>15][["s","last","first","move"]].head(40).to_string())
