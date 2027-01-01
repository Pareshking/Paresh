from base import *
r=pd.read_parquet(F+'rankings.parquet'); mem=r.Symbol.tolist()
l=px('nse_long_close.parquet'); x=l[mem]; L=x.iloc[-1]
n=x.notna().sum()
E=x.ewm(span=200,adjust=False).mean()
for d in ['2027-01-01','2026-12-01']:
    nn=x.loc[:d].notna().sum(); ok=nn[nn>=160].index; print(d,len(ok),(x.loc[d]>E.loc[d])[ok].sum(),round((x.loc[d]>E.loc[d])[ok].mean()*100,2))
for w in (252,250,249,248,245,366):
    y=x.iloc[-w:] if w<300 else x['2026-01-02':]
    hi=(L>=y.max()*0.999); lo=(L<=y.min()*1.001); print(w,y.index[0].date(),'hi',hi.sum(),'lo',lo.sum(),'exact',(L>=y.max()).sum(),(L<=y.min()).sum())
