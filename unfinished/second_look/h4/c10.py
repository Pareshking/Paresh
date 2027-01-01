import pandas as pd,json
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',['BNAGROCHEM','EFCIL']),('date','>=',pd.Timestamp('2025-07-01'))]).sort_values('date').set_index('date')
b=raw[raw.symbol=='BNAGROCHEM']; print(b.loc['2026-11-10':'2026-11-20'][['series','close','prev_close','volume']]); print(b.loc[:'2026-01-05'].tail(4)[['series','close']])
D=json.load(open('t3/BNAGROCHEM.json'));W=D['W']['BNAGROCHEM'];D=D['DATA']['BNAGROCHEM'];d0=pd.Timestamp(D['d0']);P=pd.Series({d0+pd.Timedelta(days=x[0]):x[1] for x in D['px']}); print(P.loc['2026-11-10':'2026-11-20'],P.loc['2025-12-29':'2026-01-05']); print(D['per'],W['notes'])
e=raw[raw.symbol=='EFCIL']; print(e.head(2)[['series','close']])
D=json.load(open('t3/EFCIL.json'));W=D['W']['EFCIL'];print({k:W[k] for k in('s1','notes','spanall')},D['DATA']['EFCIL']['ath'],D['DATA']['EFCIL']['d0'])
p=pd.read_parquet(A+'/files/nse_actions_pack.parquet'); print(p[(p.symbol=='BNAGROCHEM')&(pd.to_datetime(p.ex_date)>='2025-10-01')].drop_duplicates('purpose')[['date','ex_date','purpose','price_factor']])
