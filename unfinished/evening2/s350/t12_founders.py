from base import *
def run(b,tag,univ='members'):
    p=pd.read_csv(R+'/nse_index_rebuild/shares/promoters.csv',parse_dates=['date','filed']).sort_values(['ticker','date']); p['prev']=p.groupby('ticker').promoter_pct.shift(); p['pd']=p.groupby('ticker').date.shift(); p['chg']=p.promoter_pct-p.prev
    from src.loaders import nse_identity
    pos={c:k for k,c in enumerate(b.c)}; p=p[p.ticker.isin(pos)&p.chg.notna()&p.filed.notna()].copy(); p['i']=b.d.searchsorted(p.filed+pd.Timedelta(days=1)); p=p[p.i<len(b.d)]; p['j']=p.ticker.map(pos); i,j=p.i.to_numpy(),p.j.to_numpy(); k=b.M[i,j]&b.fresh[i,j]; p=p[k]; H=252; p=p[p.i+H<len(b.F)]; i,j=p.i.to_numpy(),p.j.to_numpy()
    f=b.F[i+H,j]/b.F[i,j]-1; av={d:np.nanmean((b.F[d+H]/b.F[d]-1)[b.M[d]&b.fresh[d]]) for d in np.unique(i)}; anyb={d:np.mean((b.F[d+H]/b.F[d]-1)[b.M[d]&b.fresh[d]]>b.ix[d+H]/b.ix[d]-1) for d in np.unique(i)}; p['x']=(f-np.array([av[d] for d in i]))*100; p['hit']=f>b.ix[i+H]/b.ix[i]-1; p['any']=[anyb[d] for d in i]
    print('---',tag,'filings with a change',len(p),p.filed.min().date(),p.filed.max().date())
    for nm,k in (('raised by a point or more',p.chg>=1),('cut by a point or more',p.chg<=-1),('cut by five points or more',p.chg<=-5),('raised by five or more',p.chg>=5)):
        q=p[k]; m=q.filed.dt.to_period('M'); g=q.groupby(m).x.agg(['sum','size']); g=g.reindex(pd.period_range(g.index[0],g.index[-1],freq='M'),fill_value=0); a,c=g['sum'].to_numpy(),g['size'].to_numpy(float); T=len(a); L=12; rg=np.random.default_rng(6); ix=((rg.integers(0,T,(4000,T//L+1))[:,:,None]+np.arange(L))%T).reshape(4000,-1)[:,:T]; w=a[ix].sum(1)/np.maximum(c[ix].sum(1),1); e=q.filed<'2021-07-01'; h=q.filed<q.filed.median()
        print(f'{nm:30s} n {len(q)} {q.x.mean():+.1f} [{np.percentile(w,2.5):+.1f},{np.percentile(w,97.5):+.1f}] p {2*min((w<=0).mean(),(w>0).mean()):.3f}; to mid-2021 {q.x[e].mean():+.1f} ({e.sum()}), since {q.x[~e].mean():+.1f} ({(~e).sum()}); beat the index {q.hit.mean()*100:.0f} v any {q["any"].mean()*100:.0f}; halves by count {q.x[h].mean():+.1f} {q.x[~h].mean():+.1f}; since 2018 {q.x[q.filed>="2018"].mean():+.1f}')
    return p
def level(b):
    """founders owning a lot: their share on file at each half-year, next year"""
    p=pd.read_csv(R+'/nse_index_rebuild/shares/promoters.csv',parse_dates=['date','filed']).sort_values('filed'); pos={c:k for k,c in enumerate(b.c)}; p=p[p.ticker.isin(pos)]; o=[]
    for i in b.ends('2016-06-01'):
        if i+252>=len(b.F): continue
        last=p[p.filed<=b.d[i]].groupby('ticker').promoter_pct.last(); j=np.array([pos[t] for t in last.index]); k=b.M[i,j]&b.fresh[i,j]; v=last.to_numpy()[k]; j=j[k]; r=b.F[i+252,j]/b.F[i,j]-1
        if len(v)<200: continue
        q=pd.Series(v).rank(pct=True).to_numpy(); hi,lo=q>.8,q<=.2; o.append((b.d[i],(r[hi].mean()-r[lo].mean())*100,((r[hi]<=-.3).mean()-(r[lo]<=-.3).mean())*100,pd.Series(v).rank().corr(pd.Series(r).rank())))
    o=pd.DataFrame(o,columns=['d','x','loss','link']); show('founders own most less own least, next year',o.d,o.x,L=18); show('   difference in losing 30%',o.d,o.loss,L=18); show('   link x100',o.d,o.link*100,L=18)
if __name__=='__main__':
    run(Base('old','traded'),'THEN prices'); b=Base('new'); run(b,'NOW'); level(b)
