from lib import *
pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
print(r.iloc[0].to_string()); print(list(r.columns[40:]))
print(len(S.columns), S.index[-5:])
sym=list(r.Symbol); print('missing nse_closes',[s for s in sym if s not in c],[s for s in rn.Symbol if s not in c],[s for s in r1.Symbol if s not in c])
# pass filters by own calc
def f(px):
    px=px.dropna(); e=px.ewm(span=50,adjust=False).mean().iloc[-1]; e2=px.ewm(span=200,adjust=False).mean().iloc[-1]
    w=px[px.index>=T-pd.DateOffset(years=1)]; return pd.Series(dict(c=px.iloc[-1],e50=e,e200=e2,hi=w.max(),n=len(px),n1=len(w),lo=w.min()))
for nm,R in (('750',r),('1000',r1),('nano',rn)):
    q=pd.DataFrame({s:f(c[s]) for s in R.Symbol if s in c}).T
    q['p']=(q.c>q.e50)&(q.c>=.8*q.hi)
    R2=R.set_index('Symbol'); 
    pp=(R2['Above 50 EMA'].astype(bool))&(R2['% High']>=-20)
    print(nm,'own pass',q.p.sum(),'file pass',pp.sum(),'diff',[s for s in q.index if q.p[s]!=pp[s]][:10])
    print(' cmp diff',((q.c/R2.CMP.reindex(q.index)-1).abs()>1e-4).sum(),' high diff',(((q.c/q.hi-1)*100-R2['% High'].reindex(q.index)).abs()>.1).sum())
