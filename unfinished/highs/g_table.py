import sys; S='/tmp/claude-0/s/023438141657/scratchpad'; C=f'{S}/p6a'; sys.path.insert(0,C); W=f'{S}/f2_work'
import pandas as pd, numpy as np, json
from src.engine import highest_close as hc
fin=pd.read_parquet(f'{W}/d_final.parquet'); raw=pd.read_parquet(f'{W}/b_raw.parquet').astype(float); raw.index=pd.DatetimeIndex(raw.index).astype('datetime64[ns]')
seg=pd.read_pickle(f'{W}/f_seg.pkl'); fb=pd.read_pickle(f'{W}/f_bse.pkl'); A=pd.read_pickle(f'{W}/f_scr.pkl'); t=pd.read_pickle(f'{W}/e_codes.pkl'); src=json.load(open(f'{W}/d_src.json'))
v=pd.read_parquet(f'{W}/b_verdicts.parquet'); v=v[v.verdict.isin(['applied','date swapped','demerger','small, applied','rights','large dividend'])]
ren=json.load(open(f'{W}/b_report.json'))['renames_landed']
from src.loaders.nse_prices import landed_in
v['to']=[landed_in(ren,s) for s in v['symbol']]
st=pd.read_parquet(f'{S}/rel/screener_prices.parquet').xs('Close',axis=1,level=1).apply(pd.to_numeric,errors='coerce'); st.index=pd.DatetimeIndex(st.index).astype('datetime64[ns]')
R={'750':pd.read_parquet(f'{S}/rel/rankings.parquet'),'smaller':pd.read_parquet(f'{S}/rel/rankings_nano.parquet'),'Nifty 1000 only':pd.read_parquet(f'{S}/rel/rankings_1000.parquet')}
own=pd.read_pickle(f'{W}/a_own.pkl'); J=pd.Timestamp; rows={}; full={}
for g,r in R.items():
    for s,ath,ad,cmp_ in r[['Symbol','ATH','ATH Date','CMP']].itertuples(index=False):
        if s in rows: continue
        x=fin[s].dropna(); b=seg.get(s); z=pd.concat([b,x]) if b is not None else x; full[s]=z
        hi,day=float(z.max()),z.idxmax(); od=pd.Timestamp(ad) if isinstance(ad,str) and ad else (st[s].idxmax() if s in st else pd.NaT)
        p=raw[s].dropna(); nh,nd=float(x.max()),x.idxmax()
        listed=t.at[s,'listed'] if s in t.index else pd.NaT; bf=fb.at[s,'bse_first'] if s in fb.index else pd.NaT
        rows[s]=dict(list=g,old=float(ath),old_day=od,new=hi,new_day=day,nse_high=nh,nse_day=nd,cmp=float(cmp_),diff=(hi/ath-1)*100,off_old=(cmp_/ath-1)*100,off_new=(cmp_/hi-1)*100,first=z.index[0],nse_first=x.index[0],listed=listed,bse_first=bf,source=src[s],
            scr_high=float(A[s].max()) if len(A[s]) else np.nan,scr_day=A[s].idxmax() if len(A[s]) else pd.NaT,scr_first=A[s].index[0] if len(A[s]) else pd.NaT,
            repo_high=own.at[s,'high'] if s in own.index else np.nan,repo_day=own.at[s,'day'] if s in own.index else pd.NaT,repo_certain=bool(own.at[s,'whole'] and own.at[s,'sure']) if s in own.index else None,
            whole=hc.begins(x.index[0],listed,bf),sure=hc.certain(x,p,nh,nd,float(ath)))
T=pd.DataFrame.from_dict(rows,orient='index'); T.to_pickle(f'{W}/g_table.pkl'); pd.to_pickle(full,f'{W}/g_full.pkl')
for lim in (.1,1,5): print(lim,T.assign(c=T['diff'].abs()>lim).groupby('list')['c'].agg(['sum','size']).to_dict('index'), 'higher',int((T['diff']>lim).sum()),'lower',int((T['diff']<-lim).sum()))
print(T[['new_day']].assign(y=T.new_day.dt.year,c=T['diff'].abs()>1).query('c').y.value_counts().sort_index().to_dict())
print('last day closes differ from CMP >0.5%:',[(s,round(float(full[s].iloc[-1]),2),c) for s,c in T.cmp.items() if abs(full[s].iloc[-1]/c-1)>.005][:40])
