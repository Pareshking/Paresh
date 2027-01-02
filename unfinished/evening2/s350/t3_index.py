from base import *
b=pd.read_csv(R+'/data/benchmarks.csv',parse_dates=['date']).set_index('date')['nifty500'].dropna()
def run(x,tag):
    print('=====',tag,x.index[0].date(),x.index[-1].date()); m=x.groupby(x.index.to_period('M')).last(); 
    if tag=='now': m=m[m.index<='2026-12']
    else: m=m[m.index<='2026-11']
    r=m.pct_change().dropna()*100
    # a) after a month of +10%
    f3=(m.shift(-3)/m-1)*100; f12=(m.shift(-12)/m-1)*100
    hit=r.index[(r>=10)]; 
    for n,f in (('3m',f3),('12m',f12)):
        h=f[hit].dropna(); o=f[r.index].dropna(); print('a +10% month',n,'n',len(h),'after %.1f any %.1f'%(h.mean(),o.mean()),'A %.1f v %.1f (%d)'%(h[h.index<'2010-01'].mean(),o[o.index<'2010-01'].mean(),(h.index<'2010-01').sum()),'B %.1f v %.1f'%(h[(h.index>='2010-01')&(h.index<'2018-07')].mean(),o[(o.index>='2010-01')&(o.index<'2018-07')].mean()),'C %.1f v %.1f (%d)'%(h[h.index>='2018-07'].mean(),o[o.index>='2018-07'].mean(),(h.index>='2018-07').sum()))
        # luck: blocks of months of (hit, outcome) drawn again
        d=pd.DataFrame({'h':(r>=10),'f':f.reindex(r.index)}).dropna(); a=d.to_numpy(float); rg=np.random.default_rng(1); T=len(a); L=12; v=[]
        for _ in range(4000):
            ix=((rg.integers(0,T,T//L+1)[:,None]+np.arange(L))%T).ravel()[:T]; y=a[ix]; k=y[:,0]>0; v.append(y[k,1].mean()-y[~k,1].mean() if k.any() else np.nan)
        k=a[:,0]>0; print('    gap %.1f'%(a[k,1].mean()-a[~k,1].mean()),'range',np.nanpercentile(v,[2.5,97.5]).round(1),'p',round(2*min(np.nanmean(np.array(v)<=0),np.nanmean(np.array(v)>0)),3))
    # overlapping 21-session version
    # b) month of the year
    A,S2=r[r.index<'2010-01'],r[r.index>='2010-01']; ma,mb=A.groupby(A.index.month).mean(),S2.groupby(S2.index.month).mean(); print('b link of the 12 months, before 2010 v since: %.2f'%ma.corr(mb),'rank %.2f'%ma.rank().corr(mb.rank()),'halves since 2010: %.2f'%r[(r.index>='2010-01')&(r.index<'2018-07')].pipe(lambda q:q.groupby(q.index.month).mean()).corr(r[r.index>='2018-07'].pipe(lambda q:q.groupby(q.index.month).mean())))
    w=r.index.month.isin([11,12,1,2,3,4]); print('   Nov-Apr %.2f May-Oct %.2f'%(r[w].mean(),r[~w].mean()),'n',w.sum()); d=np.where(w,1,-1)*r.values; print('   before 2010 %.2f %.2f since %.2f %.2f; since 2018 %.2f %.2f'%(A[A.index.month.isin([11,12,1,2,3,4])].mean(),A[~A.index.month.isin([11,12,1,2,3,4])].mean(),S2[S2.index.month.isin([11,12,1,2,3,4])].mean(),S2[~S2.index.month.isin([11,12,1,2,3,4])].mean(),r[(r.index>='2018-01')&w].mean(),r[(r.index>='2018-01')&~w].mean()))
    # chance of a link this big: shuffle the months within each half
    # c) calm market, d) record highs
    lr=np.log(x).diff(); v=lr.rolling(21).std(); rank=v.expanding(252).rank(pct=True); full=v.rank(pct=True)
    fmin=lambda n: (x[::-1].rolling(n,min_periods=n).min()[::-1].shift(-1)/x-1)
    for nm,rk in (('so far',rank),('whole span',full)):
        for n,t in ((63,'3 months'),(252,'a year')):
            z=fmin(n); g=z.notna()&rk.notna(); c=rk<=.2; print('c calm (%s), fall of 10%% within %s: calm %.0f others %.0f'%(nm,t,(z[g&c]<=-.1).mean()*100,(z[g&~c]<=-.1).mean()*100), 'halves', [(round((z[g&c&h]<=-.1).mean()*100),round((z[g&~c&h]<=-.1).mean()*100)) for h in (x.index<'2010',(x.index>='2010')&(x.index<'2018-07'),x.index>='2018-07')])
    rec=x>=x.cummax(); f=(x.shift(-252)/x-1); g=f.notna(); g[:1]=False
    print('d record day: up a year later %.0f, other days %.0f; mean %.1f v %.1f; days %d'%((f[g&rec]>0).mean()*100,(f[g&~rec]>0).mean()*100,f[g&rec].mean()*100,f[g&~rec].mean()*100,(g&rec).sum()),[(round((f[g&rec&h]>0).mean()*100),round((f[g&~rec&h]>0).mean()*100)) for h in (x.index<'2010',(x.index>='2010')&(x.index<'2018-07'),x.index>='2018-07')])
    # e) flat two years
    for lim in (.05,.1):
        two=x/x.shift(504)-1; q=(two.abs()<=lim); cases=[]; last=-999
        for i in np.nonzero(q.values)[0]:
            if i-last>252: cases.append(i); last=i
        o=[(x.index[i].date().isoformat(),round(float(f.iloc[i])*100,1)) for i in cases if np.isfinite(f.iloc[i])]; u=[y for _,y in o]; print('e flat two years within',lim,len(o),'up',sum(y>0 for y in u),'mean %.1f'%np.mean(u),'any day %.1f up %.0f'%(f[g].mean()*100,(f[g]>0).mean()*100),o)
    # f) first close 10% below a high
    for nm,top,arm in (('record, until a new record',x.cummax(),'rec'),('one-year high, until within 5%',x.rolling(252,min_periods=20).max(),.05),('one-year high, until a new one',x.rolling(252,min_periods=20).max(),0.0)):
        dd=(x/top-1).values; on=True; cs=[]
        for i,y in enumerate(dd):
            if on and y<=-.1: cs.append(i); on=False
            elif not on and y>=-(0 if arm in('rec',0.0) else arm): on=True
        fm=(x.shift(-21)/x-1).values; z=[fm[i] for i in cs if np.isfinite(fm[i])]; print('f after first 10%% below %s: %d cases, up a month later %.0f%%, mean %.1f; any day %.0f%%, %.1f'%(nm,len(z),np.mean(np.array(z)>0)*100,np.mean(z)*100,np.nanmean(fm[np.isfinite(fm)]>0)*100,np.nanmean(fm)*100),'before 2010 %d of %d, since 2018 %d of %d'%(sum(fm[i]>0 for i in cs if x.index[i]<pd.Timestamp('2010')),sum(x.index[i]<pd.Timestamp('2010') for i in cs),sum(fm[i]>0 for i in cs if x.index[i]>=pd.Timestamp('2018')),sum(x.index[i]>=pd.Timestamp('2018') for i in cs)))
run(b[:'2026-12-24'],'then'); run(b[:'2027-01-01'],'now')
# g) the fear index
v=pd.read_csv(R+'/data/fear_bonds_cash.csv',parse_dates=['date']).set_index('date').vix.dropna(); n50=pd.read_csv(R+'/data/benchmarks.csv',parse_dates=['date']).set_index('date').nifty50.dropna()
for ix,nm in ((n50,'Nifty 50'),(b,'Nifty 500')):
    d=pd.DataFrame({'v':v,'x':ix}).dropna(); d['f']=(d.x.shift(-21)/d.x-1)*100; hi=d.v>=d.v.quantile(.8); so=d.v>=d.v.expanding(252).quantile(.8); g=d.f.notna()
    for t,h in (('whole span',hi),('so far',so)):
        fst=h&~h.shift(1,fill_value=False).rolling(21,min_periods=1).max().astype(bool); print('g',nm,t,'after high fear %.1f, other %.1f; first day of a spell %.1f (n %d)'%(d.f[g&h].mean(),d.f[g&~h].mean(),d.f[g&fst].mean(),(g&fst).sum()),'halves',[(round(d.f[g&h&k].mean(),1),round(d.f[g&~h&k].mean(),1)) for k in (d.index<'2018-07-01',d.index>='2018-07-01',d.index>='2021-01-01')])
        mm=d.groupby(d.index.to_period('M')).last(); hm=h.groupby(h.index.to_period('M')).last().reindex(mm.index); fm=(mm.x.shift(-1)/mm.x-1)*100; a=pd.DataFrame({'h':hm.astype(float),'f':fm}).dropna().to_numpy(); rg=np.random.default_rng(2); T=len(a); L=12; w=[]
        for _ in range(4000):
            ix_=((rg.integers(0,T,T//L+1)[:,None]+np.arange(L))%T).ravel()[:T]; y=a[ix_]; k=y[:,0]>0; w.append(y[k,1].mean()-y[~k,1].mean() if k.any() and (~k).any() else np.nan)
        k=a[:,0]>0; w=np.array(w); print('    by month ends: gap %.2f'%(a[k,1].mean()-a[~k,1].mean()),np.nanpercentile(w,[2.5,97.5]).round(1),'p',round(2*min(np.nanmean(w<=0),np.nanmean(w>0)),3),'n',int(k.sum()),T)
