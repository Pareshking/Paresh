import pandas as pd
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',['GICL','NATIONSTD','TERASOFT','VIPCLOTHNG','SCODATUBES','VALIANTLAB','SADHNANIQ','UDAYJEW'])])
for t in ['GICL','NATIONSTD','TERASOFT','VIPCLOTHNG','SCODATUBES','VALIANTLAB','UDAYJEW']:
    x=raw[raw.symbol==t].sort_values('date').drop_duplicates('date').set_index('date')
    j=x.close/x.prev_close; print(t,len(x),'last',x.close.iloc[-1],'1y max',x.close.loc['2026-01-01':].max(),x.close.loc['2026-01-01':].idxmax().date(),'1y ago',x.close.loc[:'2026-01-02'].iloc[-1] if len(x.loc[:'2026-01-02']) else None,'prev_close jumps',[(str(d.date()),round(v,2)) for d,v in (x.close/x.close.shift()-1).loc['2025-06-01':].items() if abs(v)>.21])
pk=pd.read_parquet(A+'/files/nse_actions_pack.parquet'); print(pk[pk.symbol.isin(['GICL','NATIONSTD','SUPERSPIN','TERASOFT','VIPCLOTHNG','SCODATUBES','VALIANTLAB','SADHNANIQ','UDAYJEW'])&(pd.to_datetime(pk.ex_date)>='2025-01-01')][['symbol','date','ex_date','purpose','kind']].drop_duplicates(['symbol','ex_date','purpose']).to_string())
