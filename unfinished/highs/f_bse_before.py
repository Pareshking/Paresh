"""BSE's closes before a share's first NSE day (2008 on), on today's number of shares: the steps between Screener's closes (splits and free shares
taken out) and BSE's as printed say what was split, the day is the one on which BSE's own close fell by it."""
import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
def cl(p):
    x=pd.read_parquet(p).xs('Close',axis=1,level=1).apply(pd.to_numeric,errors='coerce'); x.index=pd.DatetimeIndex(x.index).astype('datetime64[ns]'); return x
fin=pd.read_parquet(f'{W}/d_final.parquet'); t=pd.read_pickle(f'{W}/e_codes.pkl'); d=pd.read_parquet(f'{W}/e_bse.parquet'); d['date']=d['date'].astype('datetime64[ns]')
sm,st=cl(f'{W}/dl/screener_max_history.parquet'),cl(f'{S}/rel/screener_prices.parquet')
def scr(s):
    """Screener's closes since 2000 on today's basis: the live store, before it the older file brought to its level."""
    a=st[s].dropna() if s in st else pd.Series(dtype=float); b=sm[s].dropna() if s in sm else pd.Series(dtype=float)
    if a.empty: return b
    if b.empty: return a
    c=a.index.intersection(b.index)
    if not len(c): return a
    k=float((a[c]/b[c]).iloc[:5].median()); return pd.concat([b[b.index<a.index[0]]*k,a])
by={c:g.set_index('date')[['close','shares']] for c,g in d.groupby('code')}
rows={}; seg={}; A={}
for s in fin.columns:
    A[s]=scr(s)
    if s not in t.index: continue
    fam=t.at[s,'fam']; code=t.at[s,'code']
    cs=[c for c in (fam if isinstance(fam,list) else [code]) if c==c and c is not None and c>=500000 and c in by]
    if not cs: continue
    B=pd.concat([by[c] for c in cs]).sort_index(); B=B[~B.index.duplicated()]; B=B[B['shares']>0]
    if B.empty: continue
    x=fin[s].dropna(); f0=x.index[0]; rows[s]={'nse_first':f0,'listed':t.at[s,'listed'],'bse_first':B.index[0]}
    pre=B[B.index<f0]
    if len(pre)<5: continue
    com=B.index.intersection(x.index)[:10]
    if not len(com): rows[s]['note']='no common day'; continue
    K=float((x[com]/B.loc[com,'close']).median()); raw=B['close'][:com[-1]]; F=pd.Series(1.0,index=raw.index); steps=[]; y=A[s]; known=pd.NaT
    c=y.index.intersection(raw.index)
    if len(c)>2:
        r=(y[c]/raw[c]).to_numpy(); known=c[0]
        for i in range(len(c)-1,0,-1):
            q=r[i]/r[i-1]
            if abs(np.log(q))>.08:
                w=raw[c[i-1]:c[i]]; m=np.log(w/w.shift(1)).dropna(); k=(m+np.log(q)).abs().idxmin() if len(m) else None
                if k is not None and abs(m[k]+np.log(q))<.25: F[F.index<k]*=1/q; steps.append((str(k.date()),round(float(1/q),4)))
    adj=(raw*K*F)[raw.index<f0]; seg[s]=adj; top=adj.idxmax()
    rows[s].update(pre_days=len(pre),K=K,bse_high=float(adj.max()),bse_day=top,raw_at=float(raw[top]),F_at=float(F[top]),shares_at=float(pre.loc[top,'shares']),nse_high=float(x.max()),steps=steps,known_from=known)
R=pd.DataFrame.from_dict(rows,orient='index'); R.to_pickle(f'{W}/f_bse.pkl'); pd.to_pickle(seg,f'{W}/f_seg.pkl'); pd.to_pickle(A,f'{W}/f_scr.pkl')
P=R[R['pre_days'].notna()]; print('on BSE before NSE (2008 on):',len(P)); h=P[P.bse_high>P.nse_high]; print('BSE high above the NSE high',len(h)); h=h.assign(r=h.bse_high/h.nse_high-1).sort_values('r',ascending=False)
print(h[['nse_first','nse_high','bse_high','bse_day','raw_at','F_at','shares_at','known_from','r','steps']].to_string())
