import pandas as pd,json,re
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
c=pd.read_parquet(A+'/files/nse_closes.parquet');sp=pd.read_parquet(A+'/files/screener_prices.parquet').xs('Close',axis=1,level=1);lc=pd.read_parquet(A+'/files/nse_long_close.parquet')
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',['ACGL','WEALTH','GUJENERGY','GUJGASLTD','KITEX','GTLINFRA'])])
for t in ['ACGL','WEALTH','GUJENERGY','GUJGASLTD']:
    x=raw[raw.symbol==t].sort_values('date'); print(t,len(x), x.date.min(),x.date.max(), x.groupby('series').date.agg(['min','max','count']).to_dict('index'))
    for n,d in (('c',c),('s',sp),('l',lc)):
        if t in d: s=d[t].dropna(); print(' ',n,len(s),s.index[0].date(),s.iloc[0],s.index[-1].date(),s.iloc[-1],'max',s.max(),s.idxmax().date())
print(raw[(raw.symbol=='WEALTH')&(raw.date>='2024-12-01')].sort_values('date').head(12)); print(raw[(raw.symbol=='WEALTH')].sort_values('date').set_index('date').loc['2025-10-20':'2025-12-10'][['series','close','prev_close','volume']].head(40))
print(raw[raw.symbol.isin(['GUJENERGY','GUJGASLTD'])].sort_values('date').set_index('date').loc['2026-06-22':'2026-07-08'][['symbol','series','close','prev_close','volume']])
for t in ['GUJENERGY']:
    print(pd.concat({'c':c[t],'s':sp[t],'l':lc[t]},axis=1).loc['2026-06-20':'2026-07-10'])
k=raw[raw.symbol=='KITEX'].sort_values('date').tail(25); print(k[['date','series','close','volume','value']])
g=c['GTLINFRA'].dropna(); r=g.pct_change().abs()*100; r=r[r.index>'2026-01-01']; print(len(r), r.median(), r[r>0].median(), (r==0).sum(), sorted(r.tolist())[120:135])
pk=pd.read_parquet(A+'/files/nse_actions_pack.parquet'); print(pk[pk.symbol.isin(['GUJENERGY','GUJGASLTD','GSPL'])&(pd.to_datetime(pk.ex_date)>='2026-01-01')][['symbol','date','ex_date','purpose','kind']].drop_duplicates(['symbol','ex_date','purpose']).to_string())
