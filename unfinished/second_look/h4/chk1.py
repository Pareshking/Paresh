import pandas as pd
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('date','>=',pd.Timestamp('2026-01-01')),('symbol','in',['PGIL','ANANDRATHI','CUB','BOSCHLTD','RELINFRA','TECHM'])])
for t,d in [('PGIL','2026-09-11'),('PGIL','2026-11-09'),('ANANDRATHI','2026-06-03'),('CUB','2026-06-12'),('BOSCHLTD','2026-12-23'),('BOSCHLTD','2026-04-08'),('BOSCHLTD','2026-08-04')]:
    x=raw[(raw.symbol==t)].set_index('date').sort_index(); d=pd.Timestamp(d); print(t,d.date()); print(x.loc[d-pd.Timedelta(days=3):d+pd.Timedelta(days=2)][['series','close','prev_close','volume']])
x=raw[raw.symbol=='RELINFRA'].set_index('date').sort_index(); print(x.tail(14)); print(x.loc[:'2026-01-10'])
p=pd.read_parquet(A+'/files/nse_actions_pack.parquet'); print(p[(p.symbol.isin(['BOSCHLTD','BHEL','HEROMOTOCO','EMAMILTD','MPHASIS','JMFINANCIL']))&(pd.to_datetime(p.ex_date)>='2025-12-15')].drop_duplicates(['symbol','ex_date','purpose'])[['symbol','date','ex_date','record_date','purpose','amount']].to_string())
