import pandas as pd
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
p=pd.read_parquet(A+'/files/nse_actions_pack.parquet'); d=pd.read_pickle(A+'/h4/all.pkl')
p=p[p.symbol.isin(d.index)&(pd.to_datetime(p.ex_date)>='2026-01-01')]
q=p[p.kind.ne('dividend')].drop_duplicates(['symbol','ex_date','purpose'])
pd.set_option('display.width',250);pd.set_option('display.max_colwidth',60)
print(q.kind.value_counts()); q=q[q.kind.isin(['split','bonus','rights','demerger'])|q.purpose.str.contains('DEMERG|RIGHT|SCHEME|ARRANG',case=False,na=False)]
print(q[['symbol','ex_date','kind','purpose','price_factor']].sort_values('ex_date').tail(130).to_string())
v=p[p.kind.eq('dividend')].drop_duplicates(['symbol','ex_date','purpose']).copy(); v['c']=[d.close.get(s) for s in v.symbol]; v['y']=v.amount/v.c*100
print(v.sort_values('y').tail(15)[['symbol','ex_date','purpose','amount','c','y']].to_string())
