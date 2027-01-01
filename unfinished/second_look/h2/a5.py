from base import *
m=members(); print(m.columns.tolist(),len(m)); mem=m['Symbol'].tolist()
c=px(); print(c.index[0],c.index[-1],len(c)); miss=[s for s in mem if s not in c]; print('missing',miss)
mem=[s for s in mem if s in c]
x=c[mem]; L=x.iloc[-1]; P=x.iloc[-2]; print('nan today',L.isna().sum()); print('rose',(L>P).sum(),'fell',(L<P).sum(),'flat',(L==P).sum())
ema=x.ewm(span=200,adjust=False).mean(); n=x.notna().sum()
for mn in (0,160,200): 
    ok=n[n>=mn].index; print('ema200 >',mn,len(ok),(L[ok]>ema.iloc[-1][ok]).sum(), round((L[ok]>ema.iloc[-1][ok]).mean()*100,2), 'sma',round((L>x.rolling(200,min_periods=160).mean().iloc[-1])[ok].mean()*100,2))
e50=x.ewm(span=50,adjust=False).mean(); print('ema50',round((L>e50.iloc[-1]).mean()*100,2))
d='2026-12-01'; print('1Dec todays members',round((x.loc[d]>ema.loc[d]).mean()*100,2))
for w in (252,250,248,365):
    y=x.iloc[-w:] if w<300 else x['2026-01-01':]
    hi=(L>=y.max()*0.999).sum(); lo=(L<=y.min()*1.001).sum(); print(w,len(y),'hi',hi,'lo',lo,'exact',(L>=y.max()).sum(),(L<=y.min()).sum())
b=pd.read_csv(D+'breadth_history.csv'); print(b.universe.value_counts()); print(b.groupby('universe').tail(2).iloc[:,:8].to_string())
u=b[b.universe.str.contains('total|750')]; print(u.tail(3).iloc[:,:8])
# 12m return
r=(L/c[mem].loc['2026-01-01']-1)*100; print('today members 12m med',r.median(), (r<-25).mean())
