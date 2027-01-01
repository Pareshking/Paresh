"""storecheck.py DAY: the filled store beside the exchange's long file: daily changes over the fifteen months, and the steps filled in"""
import pandas as pd, numpy as np, sys
P='/tmp/claude-0/s/023438141657/scratchpad/past/'; D=sys.argv[1]
s=pd.read_parquet(f'{P}{D}/serve/screener_prices.parquet').xs('Close',axis=1,level=-1); l=pd.read_parquet(f'{P}{D}/serve/nse_long_close.parquet'); l.index=pd.DatetimeIndex(l.index)
f=s.index[s.index>=pd.Timestamp(D)-pd.DateOffset(months=15)]; c=s.columns.intersection(l.columns)
a,b=s.loc[f,c].pct_change(fill_method=None),l.reindex(f)[c].pct_change(fill_method=None)
d=(a-b).abs().stack(); print('cells',len(d),'apart > 0.5 points',int((d>.005).sum()),'> 5 points',int((d>.05).sum()))
x=d[d>.03]; out=pd.DataFrame({'store':a.stack().reindex(x.index),'long':b.stack().reindex(x.index)}); print(out.round(3).head(60).to_string())
n=s.loc[f].notna().sum(); print('closes a share, lowest', n.sort_values().head(5).to_dict(),'median',n.median(),'of',len(f))
m=s.loc[f].pct_change(fill_method=None).abs(); o=[k for k in s.columns if k not in c]; q=m[o].stack(); print('shares not in the long file, moves over 25%:', q[q>.25].round(2).to_string())
