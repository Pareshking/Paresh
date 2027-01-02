from base import *
from t5_breadth import br
b=Base('new'); rg=np.random.default_rng(11)
x=b.ix0; x=x[:'2027-01-01']; d=x.index; v=x.to_numpy(float); T=len(v); f=lambda n:np.concatenate([(v[n:]/v[:-n]-1)*100,np.full(n,np.nan)])
fmin=lambda n: np.array([v[i+1:i+1+n].min()/v[i]-1 if i+n<T else np.nan for i in range(T)])
def shift(nm,flag,y,lo=126):
    """the gap between flagged and other days, and how often a flag moved round the clock by chance gives as much"""
    g=np.isfinite(y); a,y=flag[g],y[g]; n=len(y); st=lambda q:y[q].mean()-y[~q].mean(); o=st(a); z=np.array([st(np.roll(a,s)) for s in rg.integers(lo,n-lo,3000)]); r=gap(flag[g],y,d[g],504); print(f'{nm:58s} {y[a].mean():.1f} v {y[~a].mean():.1f}: gap {o:+.1f} [{r["lo"]:+.1f},{r["hi"]:+.1f}] luck by shifting {np.mean(abs(z)>=abs(o)):.2f}; halves {r["h1"]:+.1f} {r["h2"]:+.1f}, since 2018 {r["since2018"]:+.1f}')
def starts(nm,sp,y,pool=None):
    """spell starts: the whole set moved round the clock, spacing kept"""
    pool=np.nonzero(np.isfinite(y))[0] if pool is None else pool[np.isfinite(y[pool])]; pos=np.searchsorted(pool,[i for i in sp if np.isfinite(y[i])]); o=y[pool[pos]].mean(); z=np.array([y[pool[(pos+s)%len(pool)]].mean() for s in rg.integers(0,len(pool),5000)]); print(f'{nm:58s} n {len(pos)} mean {o:+.1f}, any {y[pool].mean():+.1f}; above zero {int((y[pool[pos]]>0).sum())}, any {np.mean(y[pool]>0)*100:.0f} in 100; luck by shifting: as high {np.mean(z>=o):.2f}, as low {np.mean(z<=o):.2f}')
lr=pd.Series(np.log(v)).diff(); calm=(lr.rolling(21).std().rank(pct=True)<=.2).to_numpy()
for n,t in ((63,'3 months'),(252,'a year')): m=fmin(n); y=np.where(np.isfinite(m),(m<=-.1)*100.,np.nan); shift('calm market: a 10% fall within '+t,calm,y)
rec=v>=np.maximum.accumulate(v); rec[0]=False; y=f(252); shift('record day: a year later, %',rec,y); shift('record day: up a year later, in 100',rec,np.where(np.isfinite(y),(y>0)*100.,np.nan)); shift('within 2% of the record: a year later, %',v>=.98*np.maximum.accumulate(v),y)
two=np.concatenate([np.full(504,np.nan),v[504:]/v[:-504]-1]); q=abs(two)<=.05; c=[]; last=-999
for i in np.nonzero(q)[0]:
    if i-last>252: c.append(i); last=i
starts('flat two years, a year later',c,y); print('   before 2010',sum(d[i].year<2010 for i in c),'since 2018',sum(d[i].year>=2018 for i in c))
top=np.maximum.accumulate(v)
for nm,top in (('record',np.maximum.accumulate(v)),('one-year high',pd.Series(v).rolling(252,min_periods=20).max().to_numpy())):
    dd=v/top-1; on=True; c=[]
    for i,k in enumerate(dd):
        if on and k<=-.1: c.append(i); on=False
        elif not on and k>=0: on=True
    starts(f'first close 10% below the {nm}, a month later',c,f(21))
# rare spells of breadth
a=br(b).to_numpy(); v=pd.Series(b.ix0).reindex(b.d).ffill().to_numpy(); ok=np.isfinite(a)&np.isfinite(v)&(b.d>=b.ix0.index[0]); T=len(v); f=lambda n:np.concatenate([(v[n:]/v[:-n]-1)*100,np.full(n,np.nan)])
y=np.where(ok,f(252),np.nan); sp=[i for i in spells(ok&(a<20),63)]; starts('under 20% of shares above average, a year later',sp,y)
near=ok&(v>=.95*np.fmax.accumulate(np.where(ok,v,np.nan))); n=near&(a<=40); y3=np.where(ok,f(63),np.nan); sp=spells(n,21); pool=np.nonzero(near)[0]; starts('narrow market near its record, three months',sp,y3,pool); e=[i for i in sp if b.d[i]>=EARLY]; starts('   since 2010',e,y3,np.nonzero(near&(b.d>=EARLY))[0]); starts('   five of them, without February 2000, a year later',e,y,np.nonzero(near&(b.d>=EARLY))[0]); print(a[-1].round(0),near[-1],[str(b.d[i].date()) for i in sp])
# after +10% in a month
m=pd.Series(b.ix0[:'2026-12-31']); m=m.groupby(m.index.to_period('M')).last(); r=m.pct_change(); z=((m.shift(-3)/m-1)*100).to_numpy(); h=(r>=.1).to_numpy(); d=m.index.to_timestamp(); g=np.isfinite(z); s=[z[g][np.roll(h[g],k)].mean() for k in range(6,g.sum()-6)]; print('after +10%% in a month: %.1f, luck by shifting %.2f'%(z[g&h].mean(),np.mean(np.array(s)>=z[g&h].mean())))
