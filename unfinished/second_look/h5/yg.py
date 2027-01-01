import pandas as pd
A='/tmp/claude-0/s/023438141657/scratchpad/audit2/'
p=pd.read_parquet(A+'files/screener_prices.parquet')
r=pd.read_parquet(A+'files/rankings.parquet').set_index('Symbol')
c=p.xs('Close',axis=1,level=1)
n=c.reindex(columns=r.index).notna().sum()
idx=c.index
y=n[n<260].sort_values()
first={s:c[s].first_valid_index() for s in y.index if s in c}
for s in y.index: print(s,y[s],str(first.get(s))[:10],r.loc[s,'Horizons Scored'],r.loc[s,'Short History'],r.loc[s,'12M Return'],r.loc[s,'52W High'])
print('fewer than 252:',(n<252).sum(),'253',(n<253).sum(),'126',(n<126).sum(), 'first after 1 Jan 2026:',sum(str(v)[:10]>'2026-01-01' for v in first.values()))
print(r['Horizons Scored'].value_counts(), r['Short History'].value_counts())
print('12M nan',r['12M Return'].isna().sum())
