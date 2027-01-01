import pandas as pd,numpy as np
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
c=pd.read_parquet(A+'/files/nse_closes.parquet'); s=pd.read_parquet(A+'/files/screener_prices.parquet'); sc=s.xs('Close',axis=1,level=1); sv=s.xs('Volume',axis=1,level=1)
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('date','>=',pd.Timestamp('2025-12-25'))])
print(raw.head(3),raw.dtypes)
smp=[l.split('\t')[0] for l in open(A+'/stocks.txt').read().split('\n') if l]
allc=sorted(set(c.columns)|set(sc.columns)); print(len(allc), len(set(c.columns)),len(set(sc.columns)))
r=raw[raw.series.isin(['EQ','BE','BZ','SM','ST','SZ','IV','RR'])]
mem={k:set(pd.read_parquet(A+f'/files/{f}.parquet').Symbol) for k,f in [('750','rankings'),('1000','rankings_1000'),('comb','rankings_combined'),('nano','rankings_nano')]}
rows=[]
for t in allc:
    x=sc[t].dropna() if t in sc else pd.Series(dtype=float); y=c[t].dropna() if t in c else pd.Series(dtype=float)
    z=x if len(x) else y
    if not len(z): rows.append((t,None,None,None,0,0));continue
    v=sv[t].dropna().tail(20).median() if t in sv else np.nan
    rows.append((t,z.index[0].date(),z.index[-1].date(),z.iloc[-1],len(z),v))
d=pd.DataFrame(rows,columns='t first last close n vol20'.split()).set_index('t')
for k,m in mem.items(): d[k]=[t in m for t in d.index]
d['smp']=[t in smp for t in d.index]
d.to_pickle(A+'/h4/all.pkl')
pd.set_option('display.width',200)
print('new',d[d['first']>=pd.Timestamp('2026-10-01').date()].sort_values('first').to_string())
print('cheap',d[d.close<5].to_string()); print('dear',d[d.close>40000].to_string()); print('thin',d[d.vol20<=12].to_string())
print('stale',d[d['last']<pd.Timestamp('2026-12-24').date()].to_string())
print('nolist',(~d[['750','1000','comb','nano']].any(axis=1)).sum())
