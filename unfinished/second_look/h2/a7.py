from base import *
r=pd.read_parquet(F+'rankings.parquet'); mem=r.Symbol.tolist()
c=px()[mem]; l=px('nse_long_close.parquet')[mem]
sp=pd.read_parquet(F+'screener_prices.parquet'); sp.index=pd.to_datetime(sp.index); z=sp.xs('Close',axis=1,level=1)[mem]
print('c attrs',c.index[:3], 'NaN share', c.isna().mean().mean(), l.loc['2024-09-30':].isna().mean().mean(), z.loc['2024-09-30':].isna().mean().mean(), len(z.loc['2024-09-30':]), len(l.loc['2024-09-30':]))
a=c; b=l.reindex(c.index); d=(a/b-1).abs(); print('differ >0.5%',(d>0.005).sum().sum(), (d>0.005).any().sum()); bad=(d>0.005).sum().sort_values(ascending=False); print(bad.head(25).to_dict())
b2=z.reindex(c.index); d=(a/b2-1).abs(); print('vs screener',(d>0.005).sum().sum(), (d>0.005).any().sum()); bad=(d>0.005).sum().sort_values(ascending=False); print(bad.head(25).to_dict())
e=c.ewm(span=200,adjust=False).mean().iloc[-1]; A=(c.iloc[-1]>e); 
y=l.loc['2022':]; B=y.iloc[-1]>y.ewm(span=200,adjust=False).mean().iloc[-1]
x=A.index[A!=B]; print(len(x)); print(pd.DataFrame({'c':c.iloc[-1][x],'ec':e[x],'el':y.ewm(span=200,adjust=False).mean().iloc[-1][x],'n':c[x].notna().sum(),'f':c[x].bfill().iloc[0], 'fl':b[x].bfill().iloc[0]}).to_string())
