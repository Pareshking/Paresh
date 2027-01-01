from base import *
r=pd.read_parquet(F+'rankings.parquet'); print(list(r.columns)); print(r.iloc[0].to_dict())
c=px(); mem=r.Symbol.tolist(); x=c[mem]; L=x.iloc[-1]
ema=x.ewm(span=200,adjust=False).mean().iloc[-1]; eT=x.ewm(span=200,adjust=True).mean().iloc[-1]; s=x.rolling(200).mean().iloc[-1]
print('adjF',(L>ema).sum(),'adjT',(L>eT).sum(),'sma',(L>s).sum())
q=r.set_index('Symbol'); cols=[k for k in q if '200' in k]; print(cols)
for k in cols: print(k,q[k].describe().to_dict() if q[k].dtype!=bool else q[k].sum())
# nse_long_close
l=px('nse_long_close.parquet'); print(l.index[-1],len(l)); mm=[s for s in mem if s in l]; y=l[mm].loc['2022':]; 
e=y.ewm(span=200,adjust=False,ignore_na=True).mean().iloc[-1]; print('long',len(mm),(y.iloc[-1]>e).sum(), y.iloc[-1].notna().sum())
sp=pd.read_parquet(F+'screener_prices.parquet'); sp.index=pd.to_datetime(sp.index); z=sp.xs('Close',axis=1,level=1); mm=[s for s in mem if s in z]; z=z[mm]; print('scr',len(mm),z.index[-1]); e=z.ewm(span=200,adjust=False).mean().iloc[-1]; print((z.iloc[-1]>e).sum(), z.iloc[-1].notna().sum())
