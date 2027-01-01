import pandas as pd,json
a=pd.read_parquet('../files/nse_raw_pack.parquet',filters=[('mkt','==','N'),('symbol','in',['GUJENERGY','GUJGASLTD'])]);print(a.groupby('symbol').date.agg(['min','max','count']))
d=a.set_index('date').close.sort_index()
s=pd.read_parquet('../files/screener_prices.parquet'); print([c for c in s.columns if 'GUJE' in str(c) or 'GUJGAS' in str(c)])
c=s[('GUJENERGY','Close')]; n=pd.read_parquet('../files/nse_closes.parquet'); print([x for x in n.columns if x.startswith('GUJ')])
k=json.load(open('t2/GUJENERGY.json'));D=k['DATA'][k['co']];print({x:D[x] for x in('d0','per','hi','ath','first','mk','bars')}); print(str(D['px'])[:200])
for x in ['2026-01-01','2026-01-05','2026-03-02','2026-06-29','2026-06-30','2026-07-01','2026-07-02','2026-07-03','2026-10-01','2026-12-24']:
    print(x,'raw',d.get(x),'scr',c.get(x),'nse',n['GUJENERGY'].get(x) if 'GUJENERGY' in n else None)
