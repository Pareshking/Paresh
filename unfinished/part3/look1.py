import pandas as pd, numpy as np, json
A='/tmp/claude-0/s/023438141657/scratchpad/audit2/'
s=pd.read_parquet(A+'files/screener_prices.parquet'); print(s.columns.names, s.columns.nlevels, s.shape, s.attrs if s.attrs else '')
c=s.xs('Close',axis=1,level=-1) if s.columns.nlevels==2 else None
print(c.shape); n=c.notna().sum(axis=1); print(n.groupby(n.index.to_period('Q')).agg(['count','median','min','max']))
# per stock density for 27 months to each day
L=pd.read_parquet(A+'files/nse_long_close.parquet'); print(L.index[-3:], L.dtypes.value_counts())
for D in ('2024-06-04','2026-04-08'):
    d=pd.Timestamp(D); w=L.index[(L.index<=d)][-300:]
    cc=c.reindex(w); print(D,'store stocks with a close on day',cc.loc[d].notna().sum() if d in cc.index else None,'dense>290',(cc.notna().sum()>290).sum(),'20-290',((cc.notna().sum()<=290)&(cc.notna().sum()>20)).sum(), 'long on day',L.loc[d].notna().sum())
import pyarrow.parquet as pq
for f in ('screener_prices','nse_closes','nse_long_close','nse_long_value','rankings','rankings_nano','own_test_tables'):
    m=pq.read_schema(A+f'files/{f}.parquet').metadata or {}; print(f,{k.decode():v.decode()[:600] for k,v in m.items() if k!=b'ARROW:schema' and k!=b'pandas'})
