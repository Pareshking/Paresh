from base import *
sp=pd.read_parquet(F+'screener_prices.parquet'); sp.index=pd.to_datetime(sp.index); z=sp.xs('Close',axis=1,level=1)
S=sorted(mem_at('2026-01-01')); a=((LONG.loc[:,S].ffill().iloc[-1]/LONG.loc['2026-01-01',S]-1)*100).dropna()
v=a.sort_values(); print('around median',v.iloc[366:384].round(2).to_dict())
r=pd.read_parquet(F+'rankings_combined.parquet').set_index('Symbol').Industry
cl=pd.read_csv(D+'reference/nse_classification.csv').set_index('Symbol').Sector
hi=pd.read_csv(D+'reference/historical_industries.csv'); print(hi.head(2).to_string())
lab={}
for s in S: lab[s]=r.get(s) if s in r.index else cl.get(s)
lab=pd.Series(lab); print('nolab',lab[lab.isna()].index.tolist())
p=a[[s for s in a.index if lab.get(s)=='Power']].sort_values(); print(len(p),p.median()); print(p.round(1).to_dict())
g=a.groupby(lab.reindex(a.index)).agg(['size','median']).sort_values('median'); print(g.round(2).to_string())
