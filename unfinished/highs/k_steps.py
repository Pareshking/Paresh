import pandas as pd, numpy as np, json
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
T=pd.read_pickle(f'{W}/g_table.pkl'); Z=pd.read_pickle(f'{W}/g_full.pkl'); A=pd.read_pickle(f'{W}/f_scr.pkl')
import sys; sys.path.insert(0,f'{S}/p6a')
from src.loaders.nse_prices import landed_in
ren=json.load(open(f'{W}/b_report.json'))['renames_landed']; v=pd.read_parquet(f'{W}/b_verdicts.parquet'); v=v[v.verdict.isin(['applied','date swapped','demerger','small, applied','rights','large dividend'])].copy(); v['to']=[landed_in(ren,s) for s in v['symbol']]
notes=json.load(open(f'{S}/p6a/data/nse_prices/notes.json')).get('corrections',[])
res={}
for s in T.index:
    a=A[s]; z=Z[s]; c=a.index.intersection(z.index)
    if len(c)<10: continue
    r=np.log(z[c]/a[c]); m=r.rolling(5,min_periods=3,center=True).median().dropna(); st=[]
    r5=r.rolling(5).median(); f5=r[::-1].rolling(5).median()[::-1]; j=(f5.shift(-1)-r5); k=j.abs()
    while len(k) and k.max()>.02:
        d=k.idxmax(); e=c[min(c.get_loc(d)+1,len(c)-1)]; q=float(np.exp(-j[d])); ev=v[(v.to==s)&(v.session>=d-pd.Timedelta(days=8))&(v.session<=e+pd.Timedelta(days=8))]; no=[n['before'] for n in notes if n['symbol']==s and abs((pd.Timestamp(n['before'])-e).days)<9]
        st.append((str(e.date()),round(q,3),'/'.join(f'{x.kind}:{(x.move if x.verdict=="demerger" else x.bc_factor):.3f}' for x in ev.itertuples())+(f' note {no}' if no else ''))); k=k[(k.index<d-pd.Timedelta(days=45))|(k.index>d+pd.Timedelta(days=45))]
    res[s]=sorted(st)
pd.to_pickle(res,f'{W}/k_steps.pkl')
n={s:x for s,x in res.items() if x}; print('shares whose own closes and Screener part by a lasting step >2%:',len(n),'of',len(res))
for s,x in sorted(n.items(),key=lambda q:(T.at[q[0],'list'],q[0])): print(T.at[s,'list'][:7],s,round(T.at[s,'diff'],1),T.at[s,'source'],x[:7])
