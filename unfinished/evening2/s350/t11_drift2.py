from base import *
from t10_results import *
b=Base('new'); r=pd.read_pickle(W+'react.pkl'); o60={}
def dr(r,lag,H,tag,ndays=1):
    i,j=r.i.to_numpy()+lag,r.j.to_numpy(); ok=i+H<len(b.F); q=r[ok].copy(); i,j=i[ok],j[ok]; f=b.F[i+H,j]/b.F[i,j]-1; av={d:np.nanmean((b.F[d+H]/b.F[d]-1)[b.M[d]&b.fresh[d]]) for d in np.unique(i)}; q['next']=(f-np.array([av[d] for d in i]))*100; o=[]
    for s_,g in q.groupby('quarter_end'):
        if len(g)<100: continue
        k=g.move.rank(pct=True,method='first'); o.append((s_,g.next[k>.8].mean(),g.next[k<=.2].mean()))
    o=pd.DataFrame(o,columns=['q','g','b']); x=o.g-o.b; w=(o.q<'2013')|(o.q>='2019-02'); (l,h),p=block(x,L=4); print(f'{tag}: lag {lag} next {H}: all {x.mean():+.2f} [{l:+.2f},{h:+.2f}] ahead {int((x>0).sum())} of {len(x)}; good {o.g.mean():+.2f} bad {o.b.mean():+.2f}; only the seasons tested then {x[w].mean():+.2f} ahead {int((x[w]>0).sum())} of {int(w.sum())}; 2013-18 {x[~w].mean():+.2f}; since 2018 {x[o.q>="2018"].mean():+.2f}'); return o.assign(x=x)
for lag in (0,1,2): dr(r,lag,60,'results day')
for lag in (0,1): dr(r,lag,1,'the day after alone')
# the hour: results told inside the session and after it
h=r.told.dt.hour+r.told.dt.minute/60; print('told before 15:00 %.0f%%, 15:00-15:30 %.0f%%, later %.0f%%'%((h<15).mean()*100,((h>=15)&(h<15.5)).mean()*100,(h>=15.5).mean()*100)); aft=(h>=15.5)|(h<9.25)
for nm,k in (('told outside trading hours',aft),('told in trading hours',~aft)): dr(r[k],1,60,nm)
# control: the same sizes of move on other days: for each result take the same share 30 sessions before
c=r.copy(); c['i']=c.i-30; c=c[c.i>1]; i,j=c.i.to_numpy(),c.j.to_numpy(); k=b.M[i,j]&b.fresh[i-1,j]; c=c[k]; i,j=i[k],j[k]; c['move']=(b.F[i,j]/b.F[i-1,j]-b.ix[i]/b.ix[i-1])*100; dr(c,1,25,'an ordinary day 30 sessions before, next 25'); dr(r,1,25,'results day, next 25')
# without the smallest, largest 250 by value
v=np.load(W+'cap.npy'); big=np.array([v[x,y]>=np.nanpercentile(v[x][b.M[x]],50) for x,y in zip(r.i,r.j)]); dr(r[big],1,60,'the larger half'); dr(r[~big],1,60,'the smaller half')
# does the old score know it already: control for the past 6 months' return
i,j=r.i.to_numpy(),r.j.to_numpy(); r['past']=b.F[i-1,j]/b.F[np.maximum(i-127,0),j]-1; 
pp=r.groupby('quarter_end').past.rank(pct=True); 
for nm,k in (('weaker half of the past six months',pp<=.5),('stronger half',pp>.5)): dr(r[k],1,60,nm)
