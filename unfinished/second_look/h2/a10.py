from base import *
sp=pd.read_parquet(F+'screener_prices.parquet'); sp.index=pd.to_datetime(sp.index); z=sp.xs('Close',axis=1,level=1)
r=pd.read_parquet(F+'rankings.parquet').set_index('Symbol')
cl=pd.read_csv(D+'reference/nse_classification.csv'); print(cl.columns.tolist()); print(cl.head(2).to_string())
S=sorted(mem_at('2026-01-01')); print('no screener',[s for s in S if s not in z])
fm=pd.read_parquet(D+'former_member_prices.parquet'); fm.index=pd.to_datetime(fm.index)
a=(LONG.loc[:,S].ffill().iloc[-1]/LONG.loc['2026-01-01',S]-1)*100
hv=[s for s in S if s in z]; b=(z[hv].ffill().iloc[-1]/z[hv].loc['2026-01-01']-1)*100
print('scr med',b.median(),b.notna().sum(), 'long',a.median()); d=(a[hv]-b).abs(); print(pd.DataFrame({'long':a[hv],'scr':b})[d>1].to_string())
print('nan long', a[a.isna()].index.tolist(), 'nan scr', b[b.isna()].index.tolist())
