from base import *
from t10_results import react,results
b=Base('new'); r=react(b,results(b)); H=60; n=len(b.F); cap=np.load(W+'cap.npy'); r=r[r.i+1+H<n].copy(); i,j=r.i.to_numpy()+1,r.j.to_numpy(); f=b.F[i+H,j]/b.F[i,j]-1; ix=b.ix[i+H]/b.ix[i]-1; av={q:np.nanmean((b.F[q+H]/b.F[q]-1)[b.M[q]&b.fresh[q]]) for q in np.unique(i)}; r['x']=(f-np.array([av[q] for q in i]))*100; r['beat']=(f>ix)*100.; r['cap']=cap[i-2,j]
g=r.groupby('quarter_end'); r=r[g.share.transform('size')>=100]; r['k']=r.groupby('quarter_end').move.rank(pct=True,method='first')
def two(r,tag):
    hi,lo=r[r.k>.8].groupby('quarter_end'),r[r.k<=.2].groupby('quarter_end'); o=hi.x.mean()-lo.x.mean(); show(tag,o.index,o.to_numpy(),L=4); print('    ahead',(o>0).sum(),'of',len(o),'risers %.2f fallers %.2f; beat the index by season %.1f v %.1f, pooled %.1f v %.1f; 2013-18 %.2f'%(hi.x.mean().mean(),lo.x.mean().mean(),hi.beat.mean().mean(),lo.beat.mean().mean(),r.beat[r.k>.8].mean(),r.beat[r.k<=.2].mean(),o[(o.index>='2013-03-01')&(o.index<'2019-01-15')].mean()))
two(r,'from a day later'); print('any member beats the index %.1f'%r.beat.mean())
c=r.groupby('quarter_end').cap.rank(pct=True); 
for nm,k in (('larger half',c>.5),('smaller half',c<=.5)): q=r[k].copy(); q['k']=q.groupby('quarter_end').move.rank(pct=True,method='first'); two(q,nm)
# placebo
q=r[r.i>40].copy(); i,j=q.i.to_numpy()-30,q.j.to_numpy(); q['move']=(b.F[i,j]/b.F[i-1,j]-b.ix[i]/b.ix[i-1])*100; i=i+1; 
av={z:np.nanmean((b.F[z+25]/b.F[z]-1)[b.M[z]&b.fresh[z]]) for z in np.unique(i)}; q['x']=(b.F[i+25,j]/b.F[i,j]-1-np.array([av[z] for z in i]))*100; q['k']=q.groupby('quarter_end').move.rank(pct=True,method='first'); two(q,'placebo: a day 30 sessions earlier, next 25')
