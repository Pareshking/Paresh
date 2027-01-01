import pandas as pd, numpy as np
A='/tmp/claude-0/s/023438141657/scratchpad/audit2/'; D=A+'site/data/'
a=pd.read_parquet(D+'nse_prices/actions.parquet'); a['ex_date']=pd.to_datetime(a.ex_date)
p=pd.read_parquet(A+'files/nse_actions_pack.parquet'); 
print(a.face_value.notna().sum(), a[a.face_value.notna()].head(3).to_string())
print(a.duplicated(['symbol','kind','ex_date']).sum(), a.series.value_counts().head(8).to_dict())
k=['dividend','bonus','split','rights','demerger','consolidation','scheme']
q=p[p.kind.isin(k)].copy()
for cols in (['symbol','kind','ex_date'],):
    q2=q.drop_duplicates(cols); q2=q2[(q2.ex_date>='2024-10-04')&(q2.ex_date<='2026-12-20')]
    s1=set(map(tuple,q2[cols].astype(str).values)); s2=set(map(tuple,a[(a.ex_date<='2026-12-20')][cols].astype(str).values)); print(len(s1),len(s2),len(s1&s2), list(s2-s1)[:10], list(s1-s2)[:10])
print(p.groupby(p['date'].dt.year).size())
import pyarrow.parquet as pq
print(pq.read_schema(A+'files/nse_raw_pack.parquet')); print(pq.read_schema(D+'at_limit_history.parquet'))
L=pd.read_parquet(A+'files/nse_long_close.parquet',columns=['TMPV','TATAMOTORS','TMCV','HEG','HEGAM','ETERNAL','ZOMATO'])
for d in ('2024-06-04','2025-10-13','2025-10-14','2025-11-12','2026-04-08','2027-01-01'): print(d,L.loc[d].to_dict())
s=pd.read_parquet(A+'files/screener_prices.parquet'); sc=s.xs('Close',axis=1,level=-1); print([c for c in ('TMPV','TATAMOTORS','TMCV','HEG','HEGAM','ETERNAL','ZOMATO') if c in sc.columns])
