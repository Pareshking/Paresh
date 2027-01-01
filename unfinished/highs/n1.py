import pandas as pd
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
p=pd.read_parquet(f'{S}/pbuild_work/in/nse_raw_pack.parquet',columns=['date','mkt','series','symbol','close','volume'],filters=[('series','in',["EQ","BE","RR","IV","BZ","T0","SM","ST","SZ"]),('mkt','!=','N')]); p['date']=pd.to_datetime(p['date'])
print(p.groupby(['mkt','series']).agg(n=('date','size'),s=('symbol','nunique'),a=('date','min'),b=('date','max')))
T=pd.read_pickle(f'{W}/g_table.pkl'); q=p[p.symbol.isin(T.index)]; print(q.groupby(['symbol','mkt']).agg(n=('date','size'),a=('date','min'),b=('date','max')).sort_values('n').tail(30)); print(q[q.symbol=='PANACHE'].tail(8))
q.to_parquet(f'{W}/n1_other_mkt.parquet')
