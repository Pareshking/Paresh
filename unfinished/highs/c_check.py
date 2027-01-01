import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
b=pd.read_parquet(f'{W}/b_adj.parquet').astype(float); l=pd.read_parquet(f'{S}/rel/nse_long_close.parquet').astype(float); l.index=pd.DatetimeIndex(l.index); b.index=pd.DatetimeIndex(b.index)
e=pd.read_parquet(f'{S}/rel/nse_early_close.parquet').astype(float); e.index=pd.DatetimeIndex(e.index)
last=l.index[-1]; held=[s for s in b.columns if s in l.columns and l[s].notna().any()]
print('ranked',b.shape[1],'in long',len(held),'priced on last day',int(l.loc[last,held].notna().sum()),'in early',len([s for s in b.columns if s in e.columns]))
i=b.index.intersection(l.index); i=i[i>='2008-01-01']
r=(b.loc[i,held]/l.loc[i,held]); med=r.median(); off=((r-1).abs()>.002).sum()
print('sessions only in long',len(l.index[l.index<='2026-12-24'].difference(b.index)),'only in own',len(b.index[b.index>='2008'].difference(l.index)))
x=pd.DataFrame({'off':off,'n':r.notna().sum(),'first_ratio':r.apply(lambda s:s.dropna().iloc[0] if s.notna().any() else np.nan),'last_ratio':r.apply(lambda s:s.dropna().iloc[-1] if s.notna().any() else np.nan)})
print('shares with any cell off 0.2%',(off>0).sum()); print(x[off>5].sort_values('off',ascending=False).head(40).to_string())
n=pd.read_parquet(f'{S}/nse_31dec.parquet').astype(float); n.index=pd.DatetimeIndex(n.index)
nl=[s for s in b.columns if s not in held]; print('outside long',len(nl),'of them in nse_31dec',sum(s in n.columns for s in nl),[s for s in nl if s not in n.columns][:20])
m=[s for s in nl if s in n.columns]; j=b.index.intersection(n.index); r2=(b.loc[j,m]/n.loc[j,m]); o2=((r2-1).abs()>.003).sum(); print('own vs two-year NSE file off', (o2>0).sum()); print(pd.DataFrame({'off':o2,'first':r2.apply(lambda s:s.dropna().iloc[0] if s.notna().any() else np.nan)})[o2>3].sort_values('off').tail(15))
