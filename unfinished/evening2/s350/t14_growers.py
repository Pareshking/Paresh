from base import *
from t10_results import react,results
p=pd.read_csv(R+'/data/reference/screener_quarters.csv',parse_dates=['quarter_end'],usecols=['symbol','quarter_end','net_profit']).dropna().drop_duplicates(['symbol','quarter_end']); ly=p.copy(); ly['quarter_end']=ly.quarter_end+pd.DateOffset(years=1)+pd.offsets.MonthEnd(0); p=p.merge(ly.rename(columns={'net_profit':'ly'}),on=['symbol','quarter_end']); p['g']=np.where(p.ly>0,p.net_profit/p.ly-1,np.nan)
def go(b,lag,H=60,tag=''):
    r=react(b,results(b)).reset_index(drop=True).merge(p.rename(columns={'symbol':'share'}),on=['share','quarter_end']); r=r[np.isfinite(r.g)]; r=r[r.i+lag+H<len(b.F)]; i,j=r.i.to_numpy()+lag,r.j.to_numpy(); av={q:np.nanmean((b.F[q+H]/b.F[q]-1)[b.M[q]&b.fresh[q]]) for q in np.unique(i)}; r['x']=(b.F[i+H,j]/b.F[i,j]-1-np.array([av[q] for q in i]))*100
    g=r.groupby('quarter_end'); r['k']=g.g.rank(pct=True,method='first'); r['mk']=(g.move.rank(pct=True,method='first')*5).apply(np.ceil)
    n=g.size(); ok=n[n>=100].index; r=r[r.quarter_end.isin(ok)]; o=r[r.k>.8].groupby('quarter_end').x.mean()-r[r.k<=.2].groupby('quarter_end').x.mean(); se=o.std(ddof=1)/len(o)**.5; t={7:2.365,6:2.447,8:2.306}.get(len(o)-1,2.3)
    a=r[r.k>.8].groupby(['quarter_end','mk']).x.mean()-r[r.k<=.2].groupby(['quarter_end','mk']).x.mean(); a=a.groupby(level=0).mean(); s2=a.std(ddof=1)/len(a)**.5
    print(f'{tag} lag {lag} H {H}: {o.mean():+.2f} [{o.mean()-t*se:+.2f},{o.mean()+t*se:+.2f}] t {o.mean()/se:.1f}, ahead in {(o>0).sum()} of {len(o)}; by season {o.round(1).tolist()}; within the same fifth of reactions {a.mean():+.2f} t {a.mean()/s2:.1f}')
for v,u in (('old','traded'),('new','real')):
    b=Base(v,u)
    for lag in (0,1): go(b,lag,60,v)
go(b,1,20,'new'); go(b,1,120,'new')
# hold through results: several windows
r=pd.read_pickle(W+'react.pkl'); n=len(b.F); F=b.F; ix=b.ix
for a,z in ((-5,1),(-6,0),(-3,3),(-1,0),(-1,5),(-2,5),(-5,-1),(-10,-1)):
    k=r[(r.i+a>0)&(r.i+z<n)]; i,j=k.i.to_numpy(),k.j.to_numpy(); raw=(F[i+z,j]/F[i+a,j]-1)*100; av={q:np.nanmean((F[q+z-a]/F[q]-1)[b.M[q]&b.fresh[q]])*100 for q in np.unique(i+a)}; x=raw-np.array([av[q] for q in i+a]); y=raw-(ix[i+z]/ix[i+a]-1)*100
    o=pd.DataFrame(dict(q=k.quarter_end.to_numpy(),x=x,y=y,raw=raw)); g=o.groupby('q').mean()[o.groupby('q').size()>=100]; (l,h),_=block(g.x,L=4); print(f'window {a:+d} to {z:+d}: v average share {g.x.mean():+.2f} [{l:+.2f},{h:+.2f}], v index {g.y.mean():+.2f}, raw {g.raw.mean():+.2f}; without 2013-18 v avg {g.x[(g.index<"2013-03-01")|(g.index>"2019-01-15")].mean():+.2f}')
