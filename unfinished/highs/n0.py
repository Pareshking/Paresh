import pandas as pd
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
p=pd.read_parquet(f'{S}/pbuild_work/in/nse_raw_pack.parquet',filters=[('symbol','in',['PANACHE','TANFACIND','HAWKINCOOK','MMWL'])]); p['date']=pd.to_datetime(p['date'])
print(p.groupby(['symbol','mkt','series']).agg(n=('date','size'),a=('date','min'),b=('date','max')))
raw=pd.read_parquet(f'{W}/b_raw.parquet'); T=pd.read_pickle(f'{W}/g_table.pkl')
o=[s for s in T.index if T.at[s,'source']=='own']
last=raw[o].apply(lambda x:x.last_valid_index()); print('own shares whose NSE rows end before 24 Dec 2026:',(last<'2026-12-24').sum()); print(last[last<'2026-12-20'].sort_values().to_string())
n=raw.loc['2024-01-01':,o].notna().sum(); print('sessions since 2024 <600:',(n<600).sum())
