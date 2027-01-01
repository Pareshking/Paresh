from lib import *
q=r.set_index('Symbol'); C=['1M Sharpe','3M Sharpe','6M Sharpe','9M Sharpe','12M Sharpe']
def rk(w):
    z=pd.DataFrame({c:((q[c]-q[c].mean())/q[c].std(ddof=0)).clip(-3,3) for c in C}); ww=pd.Series(w,index=C); s=(z*ww).sum(axis=1)/(z.notna()*ww).sum(axis=1); return s.sort_values(ascending=False)
a=rk([.1,.3,.3,.2,.1]); print('own',list(a.index[:20]),(a.rank(ascending=False).reindex(q.index)-q.Rank).abs().max())
b=rk([.2]*5); print('eq',list(b.index[:20]),len(set(b.index[:20])-set(q.index[:20]))); m=rk([0,0,0,0,1]); print('12',list(m.index[:20]),len(set(m.index[:20])-set(q.index[:20])))
