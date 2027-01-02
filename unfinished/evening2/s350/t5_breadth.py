from base import *
from src.engine import market_questions as mq
import itertools
def br(b): return mq._share_above_ema(b.px,200,pd.DataFrame(b.M,b.d,b.c))
def test(b,tag):
    a=br(b).to_numpy(); x=pd.Series(b.ix0).reindex(b.d).ffill().to_numpy(); x=np.where(b.d>=b.ix0.index[0],x,np.nan); T=len(x)
    # before June 1999 the index is the average of the members (only for the first spells)
    f=lambda n: np.concatenate([x[n:]/x[:-n]-1,np.full(n,np.nan)])*100
    f12,f3=f(252),f(63); ok=np.isfinite(a)&np.isfinite(x)
    print('=====',tag)
    flag=ok&(a<20); g=ok
    for q in (21,63,126):
        sp=[i for i in spells(flag,q) if np.isfinite(f12[i])]; z=f12[sp]; old=np.array([b.d[i]<EARLY for i in sp]); print(f'under 20%: spells (quiet {q}) {len(sp)}: up a year later before 2010 {int((z[old]>0).sum())} of {old.sum()}, since {int((z[~old]>0).sum())} of {(~old).sum()}; mean {z.mean():.1f}, further fall in the middle case {np.median([np.nanmin(x[i:i+252])/x[i]-1 for i in sp])*100:.1f}'); 
        if q==63: print('   ',[(str(b.d[i].date()),round(float(f12[i]),1)) for i in sp])
    k=ok&np.isfinite(f12); print('   days: up a year later under 20%%: before 2010 %.0f, since %.0f; other days %.0f %.0f'%tuple((f12[k&h&w]>0).mean()*100 for w in (flag,~flag) for h in (b.d<EARLY,b.d>=EARLY)))
    r1=pg('under 20% above average: index a year later',gap(flag[k],f12[k],b.d[k],504)); k3=ok&np.isfinite(f3); pg('   the same, three months',gap(flag[k3],f3[k3],b.d[k3],504)); k2=k&(a<25); pg('   under 25%, a year',gap((a<25)[k],f12[k],b.d[k],504))
    # narrow market near its record: index within 5% of its record, under 40% above the average
    top=np.fmax.accumulate(x); near=x>=top*.95
    for cut in (40,45,50):
        n=ok&near&(a<=cut); sp=[i for i in spells(n,63) if np.isfinite(f3[i])]; sp1=[i for i in spells(n,21) if np.isfinite(f3[i])]; print(f'narrow (within 5% of record, {cut}% or fewer): days {n.sum()} of {int((ok&near).sum())} near ({(n&(b.d>=EARLY)).sum()/max(1,(ok&near&(b.d>=EARLY)).sum())*100:.1f}% since 2010); spells {len(sp)}/{len(sp1)}:',[(str(b.d[i].date()),round(float(f3[i]),1)) for i in sp1], 'mean %.1f'%(f3[sp1].mean() if sp1 else np.nan))
        kk=k3&near; pg(f'   narrow {cut} against other days near the record, 3 months',gap(n[kk],f3[kk],b.d[kk],504)) if n[kk].sum()>20 else None
    return r1
if __name__=="__main__":
    for v,u in (("old","traded"),("new","real")): b=Base(v,u); test(b,f"{v}/{u}")
