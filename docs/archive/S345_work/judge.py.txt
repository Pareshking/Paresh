import pickle,numpy as np,sys;S='/tmp/claude-0/s/193589310734/scratchpad/res/'
o=pickle.load(open(S+'out.mc6.pkl','rb'));b7=pickle.load(open(S+'out.m750.pkl','rb'));K=(0,3,6,9,12);N=list(dict.fromkeys(k[0] for k in o));rng=np.random.default_rng(7)
H=(('2010-01','2017-12'),('2018-01','2026-11'));W=('2010-01','2026-11')
def ix(n,L=6,B=4000):
    a=np.empty((B,n),int);s=rng.integers(0,n,B);
    for t in range(n):
        a[:,t]=s;nw=rng.random(B)<1/L;s=np.where(nw,rng.integers(0,n,B),(s+1)%n)
    return a
g=lambda n,t,c,s,k=None:(sum(o[n,x,t][c]-o['baseline',x,t][c] for x in K)/5 if k is None else o[n,k,t][c]-o['baseline',k,t][c]).loc[slice(*s)].to_numpy()
I={s:ix(len(g(N[1],1.,'mt',s))) for s in(*H,W)}
T={};mx=[]
for n in N[1:]:
    y=g(n,1.,'mt',W);bt=y[I[W]].mean(1);T[n]=(y.mean(),bt.std());
    if n[0]=='R':mx.append((bt-y.mean())/bt.std())
mx=np.max(mx,0)
print('baseline before/after tax 2010 on:',[round(np.mean([1200*o['baseline',k,1.][c].loc['2010-01':].mean() for k in K]),1) for c in('m','mt')],'sales a year',np.mean([o['baseline',k,1.]['sold'][126:].mean()*12 for k in K]).round())
for n in N[1:]:
    r=[];ok=True
    for s in H:
        y=g(n,1.,'mt',s);p=(y[I[s]].mean(1)>0).mean();d=sum(g(n,1.,'mt',s,k).mean()>0 for k in K);dbl=1200*g(n,2.,'mt',s).mean();r.append(f'{1200*y.mean():+.1f} ({100*p:.0f}% d{d} x2 {dbl:+.1f})');ok&=p>=.9 and d>=4 and dbl>0 and y.mean()>0
    f=np.mean([o[n,k,1.]['fallt'][1]-o['baseline',k,1.]['fallt'][1] for k in K]);ok&=f>=-2
    p=(mx>=T[n][0]/T[n][1]).mean();y=g(n,1.,'mt',W);ci=np.percentile(1200*y[I[W]].mean(1),[2.5,97.5]).round(1)
    s7=1200*np.mean([(b7[n,k,1.]['mt']-b7['baseline',k,1.]['mt']).mean() for k in K])
    print(f'{n:28}',*r,'| all %+.1f'%(1200*y.mean()),ci,'before tax %+.1f'%(1200*g(n,1.,"m",W).mean()),'fall %+.1f'%f,'sales %.0f'%np.mean([o[n,k,1.]['sold'][126:].mean()*12 for k in K]),'750 %+.1f'%s7,'corr p %.2f'%p,'PASS' if ok and p<.05 and s7>-2 else 'promising' if ok and s7>-2 else 'no')
