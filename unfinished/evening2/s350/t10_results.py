from base import *
def results(b):
    r=pd.read_csv(S+'s360/out/results_used.csv',usecols=['share','quarter_end','told','result_session'],parse_dates=['quarter_end','told','result_session']).dropna().drop_duplicates(['share','quarter_end'])
    return r
def react(b,r,lag=0):
    pos={c:k for k,c in enumerate(b.c)}; r=r[r.share.isin(pos)].copy(); r['i']=b.d.get_indexer(r.result_session); r=r[(r.i>0)]; r['j']=r.share.map(pos); i,j=r.i.to_numpy(),r.j.to_numpy(); k=b.M[i,j]&b.fresh[i,j]&b.fresh[i-1,j]; r=r[k]; i,j=i[k],j[k]
    r['move']=(b.F[i,j]/b.F[i-1,j]-b.ix[i]/b.ix[i-1])*100
    return r
def drift(b,r,tag,H=60,seas=None):
    i,j=r.i.to_numpy(),r.j.to_numpy(); ok=i+H<len(b.F); r=r[ok].copy(); i,j=i[ok],j[ok]; 
    fwd=(b.F[i+H,j]/b.F[i,j]-1); ix=b.ix[i+H]/b.ix[i]-1; uniq=np.unique(i); av={q:np.nanmean((b.F[q+H]/b.F[q]-1)[b.M[q]&b.fresh[q]]) for q in uniq}; r['next']=(fwd-np.array([av[q] for q in i]))*100; r['beat']=(fwd>ix)*100.
    out=[]
    for q,g in r.groupby('quarter_end'):
        if len(g)<100: continue
        k=g.move.rank(pct=True,method='first'); hi,lo=g[k>.8],g[k<=.2]; out.append((q,hi.next.mean()-lo.next.mean(),hi.next.mean(),lo.next.mean(),hi.beat.mean(),lo.beat.mean(),len(g)))
    o=pd.DataFrame(out,columns=['q','x','good','bad','bg','bb','n']); print('---',tag,len(o),'seasons',o.q.iloc[0].date(),o.q.iloc[-1].date(),'ahead in %d; good side %.1f, bad side %.1f; beat the index %.0f v %.0f'%((o.x>0).sum(),o.good.mean(),o.bad.mean(),o.bg.mean(),o.bb.mean())); show('best fifth of reactions less worst fifth, next %d sessions'%H,o.q,o.x,L=4)
    for a,z,t in (('2009','2013','2009/10-12'),('2013','2019-02','March 2013 to December 2018 (never tested then)'),('2019-02','2022-04','2019 to March 2022'),('2022-04','2030','since June 2022')):
        k=o[(o.q>=a)&(o.q<z)]; 
        if len(k)>3: (l,h),p=block(k.x,L=4); print('    %-50s %+.1f [%+.1f,%+.1f] ahead in %d of %d; bad side %+.1f good side %+.1f'%(t,k.x.mean(),l,h,(k.x>0).sum(),len(k),k.bad.mean(),k.good.mean()))
    (l,h),p=block(o.bad,L=4); print('    bad side alone %.1f [%.1f,%.1f] p %.3f'%(o.bad.mean(),l,h,p)); (l,h),p=block(o.good,L=4); print('    good side alone %.1f [%.1f,%.1f] p %.3f'%(o.good.mean(),l,h,p))
    return o,r
if __name__=='__main__':
    for v,u in (('old','traded'),('new','real')):
        b=Base(v,u); r=react(b,results(b)); print(v,'results',len(r),'moved over 5%%: %.0f%%'%((r.move.abs()>5).mean()*100),'by period',[round((r[(r.quarter_end>=a)&(r.quarter_end<z)].move.abs()>5).mean()*100) for a,z in (('2009','2013'),('2013','2019-02'),('2019-02','2030'))]); hole=(r.quarter_end>='2013-03-01')&(r.quarter_end<'2019-01-15')
        o,_=drift(b,r[~hole],v+' without 2013-18, as then'); o,q=drift(b,r,v+' every season'); 
    # a fall of 10% on results day, a year later
    drift(b,r,'new, 120 sessions',H=120); drift(b,r,'new, 20 sessions',H=20)
    r.to_pickle(W+'react.pkl')
