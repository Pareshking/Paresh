import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad'
n=pd.read_parquet(f'{S}/rel/rankings_nano.parquet').set_index('Symbol'); a=pd.read_parquet(f'{S}/rel/rankings.parquet').set_index('Symbol')
p=pd.read_parquet(f'{S}/rel/screener_prices.parquet'); c=p.xs('Close',axis=1,level=1).apply(pd.to_numeric,errors='coerce'); c.index=pd.DatetimeIndex(c.index)
for nm,r in (('nano',n),('750',a)):
    f=c.max().reindex(r.index); d=(r['ATH']/f-1); print(nm,d.describe(percentiles=[.5,.9,.99]).round(4).to_dict()); o=d.abs().sort_values(ascending=False).head(12); print(pd.DataFrame({'ath':r['ATH'],'store':f,'d':d,'dd':c.idxmax().reindex(r.index),'rdate':r['ATH Date'],'first':c.apply(lambda s:s.first_valid_index()).reindex(r.index)}).loc[o.index])
print((c.max().index).is_unique); first=c.apply(lambda s:s.first_valid_index()); print(first.reindex(n.index).dt.year.value_counts().sort_index())
