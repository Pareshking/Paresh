from base import *
sp=pd.read_parquet(F+'screener_prices.parquet'); sp.index=pd.to_datetime(sp.index); Z=sp.xs('Close',axis=1,level=1)
r=pd.read_parquet(F+'rankings.parquet').set_index('Symbol').Industry
cl=pd.read_csv(D+'reference/nse_classification.csv').set_index('Symbol').Sector
al={'HEG':'HEGAM','ICICIPRULI':'ICICILIFE'}
def lab(s):
    for q in (s,al.get(s)):
        if q in r.index: return r[q]
    return cl.get(s)
fix={'Oil, Gas & Consumable Fuels':'Oil Gas & Consumable Fuels'}
def tab(src):
    out={}
    for n,a in [('1m','2026-12-01'),('3m','2026-10-01'),('6m','2026-07-01'),('12m','2026-01-01')]:
        S=sorted(mem_at(a)); h=[s for s in S if s in src]; v=((src[h].ffill().iloc[-1]/src[h].loc[a]-1)*100).dropna()
        g=v.groupby([fix.get(lab(s),lab(s)) for s in v.index]); out[n]=g.median().round(1); out[n+'n']=g.size(); out[n+' all']=v.median()
    o=pd.DataFrame({k:out[k] for k in out if 'all' not in k}); print({k:round(out[k],2) for k in out if 'all' in k}); return o
t=tab(LONG); print(t.to_string()); 
sc=Z.combine_first(LONG); t2=tab(sc); print((t2['12m']-t['12m'])[lambda x:x.abs()>0.05], (t2['6m']-t['6m'])[lambda x:x.abs()>0.05])
# breadth per sector
E=LONG.ewm(span=200,adjust=False).mean()
for d in ['2027-01-01','2026-12-01']:
    S=[s for s in (sorted(mem_at(d)) if d<'2027' else r.index) ]; nn=LONG[S].loc[:d].notna().sum(); S=[s for s in S if nn[s]>=160]; x=(LONG.loc[d,S]>E.loc[d,S]); g=x.groupby([fix.get(lab(s),lab(s)) for s in S]).agg(['sum','size']); print(d); print(g.T.to_string())
raw=pd.read_parquet(F+'nse_raw_pack.parquet',filters=[('symbol','==','PTC')]); raw=raw[raw.series=='EQ'].set_index('date'); print(raw.loc[['2025-12-31','2026-01-01','2026-10-06','2026-10-07','2026-10-08','2026-10-09'],['close','prev_close']]); print(px()['PTC'].iloc[-1])
