from lib import *
def f(px):
    px=px.dropna(); e=px.ewm(span=50,adjust=False).mean().iloc[-1]; e2=px.ewm(span=200,adjust=False).mean().iloc[-1]
    w=px[px.index>=T-pd.DateOffset(years=1)]; return pd.Series(dict(c=px.iloc[-1],e50=e,e200=e2,hi=w.max(),n=len(px),n1=len(w),lo=w.min()))
for nm,R in (('750',r),('1000',r1),('nano',rn)):
  for pn,P in (('S',S),('L',L)):
    q=pd.DataFrame({s:f(P[s]) for s in R.Symbol if s in P and P[s].notna().any()}).T
    q['p']=(q.c>q.e50)&(q.c>=.8*q.hi)
    R2=R.set_index('Symbol'); 
    pp=(R2['Above 50 EMA'].astype(bool))&(R2['% High']>=-20)
    h=((q.c/q.hi-1)*100-R2['% High'].reindex(q.index)).abs()
    print(nm,pn,len(q),'of',len(R),'own pass',int(q.p.sum()),'file pass',int(pp.sum()),'diff',[s for s in q.index if q.p[s]!=pp[s]][:10],'cmp',((q.c/R2.CMP.reindex(q.index)-1).abs()>1e-4).sum(),'high',list(h[h>.1].index))
    if nm=='750' and pn=='S': q.to_pickle('q750.pkl')
x=pd.DataFrame({'S':S.loc[T],'c':c.loc[T].reindex(S.columns),'L':L.loc[T].reindex(S.columns)})
print('S vs c',((x.S/x.c-1).abs()>1e-4).sum(),'S vs L',((x.S/x.L-1).abs()>1e-4).sum(), 'no S', [s for s in r.Symbol if s not in S or pd.isna(S.loc[T,s])],[s for s in rn.Symbol if s not in S or pd.isna(S.loc[T,s])])
rp=pd.read_parquet(F+'nse_raw_pack.parquet',filters=[('date','>=',pd.Timestamp('2026-12-01'))]); print(rp.dtypes); print(rp.mkt.value_counts(),rp[rp.date==T].groupby(['mkt','series']).size()); rp.to_pickle('raw_dec.pkl')
