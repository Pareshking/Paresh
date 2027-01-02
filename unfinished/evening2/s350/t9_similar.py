from base import *
from src.engine import market_questions as mq
def run(b,tag,end=None):
    x=pd.Series(b.ix0); x=x[:end] if end else x; d=x.index; br=mq._share_above_ema(b.px,200,pd.DataFrame(b.M,b.d,b.c)).reindex(d).ffill(); lr=np.log(x).diff()
    f=pd.DataFrame({'r1':x/x.shift(21)-1,'r3':x/x.shift(63)-1,'r12':x/x.shift(252)-1,'high':x/x.rolling(252).max()-1,'vol':lr.rolling(21).std(),'above':br}); m=f.groupby(f.index.to_period('M')).tail(1).dropna(); pos=d.get_indexer(m.index); X=x.to_numpy()
    for H,t in ((63,'3 months'),(252,'12 months')):
        y=np.array([X[p+H]/X[p]-1 if p+H<len(X) else np.nan for p in pos]); o=[]
        for i in range(len(m)):
            k=np.array([q for q in range(i) if pos[q]+H<=pos[i]]); 
            if len(k)<48 or not np.isfinite(y[i]): continue
            Z=m.to_numpy()[k]; mu,sd=Z.mean(0),Z.std(0); dist=(((Z-mu)/sd-(m.to_numpy()[i]-mu)/sd)**2).sum(1); n=k[np.argsort(dist)[:20]]; o.append((m.index[i],y[n].mean(),y[k].mean(),y[i]))
        o=pd.DataFrame(o,columns=['d','sim','usual','got']); e=((o.got-o.usual)**2-(o.got-o.sim)**2)*1e4; R2=1-((o.got-o.sim)**2).sum()/((o.got-o.usual)**2).sum(); (lo,hi),p=block(e,L=24); A=o.d<EARLY
        print(tag,t,'n',len(o),o.d.iloc[0].date(),'gain over the usual average (R2) %.2f; before 2010 %.2f, since %.2f, since 2018 %.2f'%(R2,*[1-((o.got-o.sim)[k]**2).sum()/((o.got-o.usual)[k]**2).sum() for k in (A,~A,o.d>='2018')]),'right direction %.0f%%, always up %.0f%%'%((np.sign(o.sim)==np.sign(o.got)).mean()*100,(o.got>0).mean()*100),'link of forecast and outcome %.2f; halves %.2f %.2f'%(o.sim.corr(o.got),o.sim[:len(o)//2].corr(o.got[:len(o)//2]),o.sim[len(o)//2:].corr(o.got[len(o)//2:])),'p',round(p,2))
        rg=np.random.default_rng(4); T=len(o); L=24; ix=((rg.integers(0,T,(3000,T//L+1))[:,:,None]+np.arange(L))%T).reshape(3000,-1)[:,:T]; s,g=o.sim.to_numpy()[ix],o.got.to_numpy()[ix]; c=((s-s.mean(1,keepdims=True))*(g-g.mean(1,keepdims=True))).mean(1)/s.std(1)/g.std(1); print('      link range',np.percentile(c,[2.5,97.5]).round(2))
if __name__=='__main__': run(Base('old','traded'),'THEN','2026-12-24'); run(Base('new'),'NOW')
