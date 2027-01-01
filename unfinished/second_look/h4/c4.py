import json,pandas as pd
j=json.load(open('t2/GUJENERGY.json'));D=j['DATA']['GUJENERGY'];W=j['W']['GUJENERGY'];d0=pd.Timestamp(D['d0'])
P=pd.Series({d0+pd.Timedelta(days=x[0]):x[1] for x in D['px']})
print(P.loc['2026-06-20':'2026-07-06'],P.loc['2026-01-01':'2026-01-08']); print(D['per'],D['hi'],D['ath']); print(W['notes'],W['checks'])
print(j['PAID'],W['s8'],W['small'])
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','==','GUJGASLTD')]).sort_values('date').set_index('date'); print(raw.loc['2026-01-01':'2026-01-08'].close, raw.close.max(), raw.close.idxmax())
