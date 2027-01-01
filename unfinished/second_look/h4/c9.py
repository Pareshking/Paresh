import pandas as pd
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
lc=pd.read_parquet(A+'/files/nse_long_close.parquet')
for t,p in (('JSWDULUX',245.01),('ASHOKA',103.77)):
    if t in lc: s=lc[t].dropna(); print(t,s[s>=p].index[0],s.index[0])
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',['SADHNANIQ']),('date','>=',pd.Timestamp('2025-12-29'))]).sort_values('date'); print(raw.head(5)[['date','series','close']])
b=pd.read_csv(A+'/site/data/benchmarks.csv'); print(b.columns.tolist()[:12]); 
b2=pd.read_csv(A+'/site/data/benchmark_indices.csv',nrows=3); print(b2.columns.tolist()[:12])
r=pd.read_csv(A+'/site/data/nse_indices_recent.csv'); print(r.columns.tolist(), r.head(2).to_dict('records'))
x=[c for c in r.columns]; 
