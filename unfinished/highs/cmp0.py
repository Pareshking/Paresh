import pandas as pd, numpy as np, json
S='/tmp/claude-0/s/023438141657/scratchpad'
R={k:pd.read_parquet(f'{S}/rel/{f}.parquet').set_index('Symbol') for k,f in (('750','rankings'),('1000','rankings_1000'),('comb','rankings_combined'),('nano','rankings_nano'))}
snap=pd.read_csv(f'{S}/p6a/data/nse_all_time_highs.csv').set_index('Symbol')
print({k:len(v) for k,v in R.items()}, 'union',len(set().union(*[v.index for v in R.values()])))
a=R['750']; n=R['nano']; k=R['1000']
print('nano & 750',len(n.index.intersection(a.index)),'1000 not in 750',len(k.index.difference(a.index)),'1000-750-nano',len(k.index.difference(a.index).difference(n.index)))
x=(a['ATH']/snap['ATH'].reindex(a.index)-1).abs(); print('750: ranking differs from list',(x>1e-6).sum(), x.isna().sum()); print(a[x>1e-6][['ATH','ATH Date','CMP']].join(snap['ATH'].rename('list')))
print('smaller in list', n.index.isin(snap.index).sum())
p=pd.read_parquet(f'{S}/rel/screener_prices.parquet'); print(p.index[:2],p.index[-2:],type(p.columns))
c=p.xs('Close',axis=1,level=1).apply(pd.to_numeric,errors='coerce'); c.index=pd.DatetimeIndex(c.index)
for since in ('2024-10-01','2024-12-31','2024-12-01','2016-01-01'):
    m=c[since:].max(); y=(n['ATH']/m.reindex(n.index)-1).abs(); print(since,'nano equal to the window max',(y<1e-4).sum(),'of',y.notna().sum())
full=c.max().reindex(n.index); d=full/n['ATH']-1; print('nano: store whole-history max above the shown one by >1%',(d>.01).sum()); print(c.shape,c.index[0],c.index[-1]); print(c.notna().sum(axis=1).iloc[[0,50,200,400,-600,-500,-400,-1]])
