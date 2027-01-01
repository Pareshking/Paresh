"""Second pass: BSE's closes where NSE has none (own shares: every gap; all: before the first NSE day), actions the rules miss, missed splits before 2008."""
import pandas as pd, numpy as np, json
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
fin=pd.read_parquet(f'{W}/d_final.parquet'); raw=pd.read_parquet(f'{W}/b_raw.parquet').astype(float); raw.index=pd.DatetimeIndex(raw.index).astype('datetime64[ns]')
src=json.load(open(f'{W}/d_src.json')); A=pd.read_pickle(f'{W}/f_scr.pkl'); codes=pd.read_pickle(f'{W}/e_codes.pkl')
d=pd.read_parquet(f'{W}/e_bse.parquet'); d['date']=d['date'].astype('datetime64[ns]'); d=d[d['shares']>0]; by={c:g.drop_duplicates('date').set_index('date')['close'].sort_index() for c,g in d.groupby('code')}
J=pd.Timestamp('2008-01-01'); SIMPLE=[1/30,1/20,1/15,1/10,1/5,1/4,1/3,1/2,2/5]
EXTRA=[('WALCHANNAG','2008-02-25',.1,"NSE list: Fv Spl-Rs10tors2/Bon-1:1, not parsed"),('TIL','2024-03-22',.279148,"NSE list: rights 28:10 at par, under the floor of 0.3")]
full,log={}, []
for s in fin.columns:
    x=fin[s].dropna()
    for e,day,f,why in EXTRA:
        if e==s: x=x.where(x.index>=day,x*f); log.append((s,day,f,why))
    isb=pd.Series(False,index=x.index); fam=codes.at[s,'fam'] if s in codes.index else None
    cs=[c for c in (fam if isinstance(fam,list) else []) if c>=500000 and c in by]; segs=[]
    if cs:
        B=pd.concat([by[c] for c in cs]).sort_index(); B=B[~B.index.duplicated()]; p=raw[s].reindex(x.index); k=(x/p).ffill().bfill()
        out=B[~B.index.isin(x.index)]; out=out[out.index<x.index[-1]] if src[s]=='own' else out[out.index<x.index[0]]
        nxt=x.index.searchsorted(out.index); add=[]
        for j,g in out.groupby(nxt):
            K=float(k.iloc[j]); Kp=float(k.iloc[j-1]) if j else K; f=x.index[j]; F=pd.Series(1.0,index=g.index); y=A[s]
            if len(g)>10 or j==0:
                b=B[g.index[0]:f+pd.Timedelta(days=20)]; c=y.index.intersection(b.index)
                if len(c)>2:
                    r=(y[c]/b[c]).to_numpy()
                    for i in range(len(c)-1,0,-1):
                        q=r[i]/r[i-1]
                        if abs(np.log(q))>.08:
                            m=np.log(b[c[i-1]:c[i]]/b[c[i-1]:c[i]].shift(1)).dropna(); kk=(m+np.log(q)).abs().idxmin() if len(m) else None
                            if kk is not None and abs(m[kk]+np.log(q))<.25:
                                if kk<=f and not (kk==f or kk>g.index[-1]) or j==0 and kk<f: F[F.index<kk]*=1/q; log.append((s,str(kk.date()),round(1/q,4),'BSE only: step between BSE and Screener'))
                # a fall to a simple part that nothing explains, before Screener's closes reach
                u=(g*K*F); m=u/u.shift(1)
                for dd,v in m[m<.6].items():
                    sn=min(SIMPLE,key=lambda z:abs(np.log(v/z)))
                    if abs(np.log(v/sn))<.25: F[F.index<dd]*=sn; log.append((s,str(dd.date()),round(sn,4),f'BSE only: fell to {v:.3f}, no action on file'))
            elif abs(K/Kp-1)>.02 and j:                       # an action inside a short gap: the side on which the price meets
                w=x.iloc[j-1]; a=(g*K); F=pd.Series(np.where((a/w-1).abs()>(g*Kp/w-1).abs(),Kp/K,1.0),index=g.index)
            add.append(g*K*F); segs.append((g.index[0],g.index[-1],len(g)))
        if add:
            z=pd.concat(add); x=pd.concat([x,z]).sort_index(); isb=pd.concat([isb,pd.Series(True,index=z.index)]).sort_index()
    if src[s]!='long+early':                                 # before 2008 by NSE's list alone
        o=x[x.index<J+pd.Timedelta(days=5)]; m=o/o.shift(1)
        for dd,v in m[m<.6].items():
            sn=min(SIMPLE,key=lambda z:abs(np.log(v/z)))
            if abs(np.log(v/sn))<.25: x=x.where(x.index>=dd,x*sn); log.append((s,str(dd.date()),round(sn,4),f'NSE before 2008: fell to {v:.3f}, no action on file'))
            else: log.append((s,str(dd.date()),1,f'NSE before 2008: fell to {v:.3f}, left'))
    full[s]=pd.DataFrame({'x':x,'bse':isb.reindex(x.index)})
pd.to_pickle(full,f'{W}/n_full.pkl'); L=pd.DataFrame(log,columns=['s','day','f','why']); L.to_csv(f'{W}/n_log.csv',index=False)
print(L.why.str.replace(r'[\d.]+','',regex=True).value_counts()); print(L[~L.why.str.startswith('BSE only: step')].to_string())
