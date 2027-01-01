import pandas as pd
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',['KAPSTON','VEDL','HINDWAREAP','SADHNANIQ']),('date','>=',pd.Timestamp('2025-09-01'))]).drop_duplicates(['symbol','date']).set_index('date').sort_index()
def w(t,a,b): print(t); print(raw[raw.symbol==t].loc[a:b][['series','close','prev_close','volume']])
w('KAPSTON','2026-03-03','2026-03-10');w('KAPSTON','2026-12-08','2026-12-11');w('VEDL','2026-04-28','2026-05-05');w('VEDL','2026-01-01','2026-01-02');w('HINDWAREAP','2026-12-04','2026-12-24');w('SADHNANIQ','2026-02-10','2026-03-20')
