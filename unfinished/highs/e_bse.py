import sys; S='/tmp/claude-0/s/023438141657/scratchpad'; C=f'{S}/p6a'; sys.path.insert(0,C); W=f'{S}/f2_work'; I=f'{S}/pbuild_work/in'
import pandas as pd, numpy as np, resource
fin=pd.read_parquet(f'{W}/d_final.parquet')
q=pd.read_csv(f'{C}/data/reference/nse/equity_l.csv',keep_default_na=False); q.columns=[c.strip() for c in q.columns]; q.index=q['SYMBOL'].str.strip()
isin=q['ISIN NUMBER'].str.strip().reindex(fin.columns); listed=pd.to_datetime(q['DATE OF LISTING'],format='mixed',dayfirst=True).reindex(fin.columns); print('no isin',list(isin.index[isin.isna()]))
u=pd.read_parquet(f'{I}/bse_daily.parquet',columns=['code','isin']).dropna().drop_duplicates(); print(len(u))
from src.loaders.nse_identity import isin_history
h=isin_history(); print(h.head(3).to_string())
m={}
g=u.groupby('isin')['code'].agg(list).to_dict(); pre=u.assign(p=u['isin'].str[:9]).groupby('p')['code'].agg(lambda c:sorted(set(c))).to_dict()
for s in fin.columns:
    i=isin[s]
    if pd.isna(i): continue
    c=g.get(i) or []
    m[s]=(int(c[-1]) if c else None, i, pre.get(i[:9]))
t=pd.DataFrame(m,index=['code','isin','fam']).T; t['listed']=listed; print('with code',t['code'].notna().sum(),'without',list(t.index[t['code'].isna()])[:60]); print('several codes',[(s,f) for s,f in t['fam'].items() if isinstance(f,list) and len(f)>1][:40])
t.to_pickle(f'{W}/e_codes.pkl')
codes=sorted({int(c) for c in t['code'].dropna()}|{int(c) for f in t['fam'].dropna() for c in f})
d=pd.read_parquet(f'{I}/bse_daily.parquet',columns=['date','code','close','shares'],filters=[('code','in',codes)]); d['date']=pd.to_datetime(d['date']); d=d[(d['close']>0)]
d.to_parquet(f'{W}/e_bse.parquet'); print(d.shape,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
