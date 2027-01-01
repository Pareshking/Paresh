import pickle,numpy as np,pandas as pd
S='/tmp/claude-0/s/023438141657/scratchpad/ath/'; D={**pickle.load(open(S+'s410_1999.pkl','rb')),**pickle.load(open(S+'s410_2010.pkl','rb'))}
def yr(e): d=(e.index[-1]-e.index[0]).days/365.25; return 100*((e.iloc[-1]/e.iloc[0])**(1/d)-1)
def fall(e): return 100*(e/e.cummax()-1).min()
def era(e,a,b):
    x=e[:b]; return x[x.index>=(e[:a].index[-1] if len(e[:a]) else e.index[0])]
def mon(e): return np.log(e.resample('ME').last()).diff().dropna()
P={'nifty_500:1999-07':[('1999-2001','1999-06-30','2001-12-31'),('1999-2002','1999-06-30','2002-12-31'),('2003-2009','2002-12-31','2009-12-31'),('2002-2026','2001-12-31','2026-11-30'),('2003-2026','2002-12-31','2026-11-30'),('1999-2009','1999-06-30','2009-12-31'),('2010-2017','2009-12-31','2017-12-31'),('2018-2026','2017-12-31','2026-11-30')],
   'nifty_500:2010-01':[('2010-2017','2009-12-31','2017-12-31'),('2018-2026','2017-12-31','2026-11-30')]}
E5=(0,4,8,12,16)
for r in P:
    print('\n##',r); ds=[]; rows=[]
    for e in E5:
        a,b=D[r,'year',e,.8],D[r,'ever',e,.8]; x,y=a['equity'],b['equity']; assert x.index.equals(y.index)
        m,n=x.resample('ME').last(),y.resample('ME').last(); p,q=(m/m.shift(36)).dropna(),(n/n.shift(36)).dropna(); w=(q>p)
        d=(mon(y)-mon(x)).dropna(); ds.append(d); rows.append((yr(x),yr(y),a['post'],b['post'],fall(x),fall(y),100*w.mean()))
        # stretches that do not overlap: every 36th month
        z=w.iloc[::36]; print(f"day -{e:2d}: {yr(x):.2f} -> {yr(y):.2f} ({yr(y)-yr(x):+.2f}); after tax {a['post']:.2f} -> {b['post']:.2f} ({b['post']-a['post']:+.2f}); fall {fall(x):.1f} -> {fall(y):.1f}; three-year stretches ahead {int(w.sum())} of {len(w)} = {100*w.mean():.0f}%, apart {int(z.sum())} of {len(z)}; t {d.mean()/d.std()*len(d)**.5:+.2f}")
    M=np.array(rows).mean(0); print('mean of five: %.2f -> %.2f (%+.2f); after tax %.2f -> %.2f (%+.2f); fall %.1f -> %.1f; stretches %.0f%%'%(M[0],M[1],M[1]-M[0],M[2],M[3],M[3]-M[2],M[4],M[5],M[6]))
    d=pd.concat(ds,axis=1).mean(axis=1); print('lead of the five together, t %+.2f over %d months'%(d.mean()/d.std()*len(d)**.5,len(d)))
    for n,f,t in P[r]:
        v=[(yr(era(D[r,'year',e,.8]['equity'],f,t)),yr(era(D[r,'ever',e,.8]['equity'],f,t)),fall(era(D[r,'year',e,.8]['equity'],f,t)),fall(era(D[r,'ever',e,.8]['equity'],f,t))) for e in E5]
        m=np.array(v).mean(0); print(f"  {n}: month-end {v[0][0]:.1f} -> {v[0][1]:.1f} ({v[0][1]-v[0][0]:+.1f}); five days {m[0]:.1f} -> {m[1]:.1f} ({m[1]-m[0]:+.1f}), ahead on {sum(k[1]>k[0] for k in v)} of 5; fall {m[2]:.0f} -> {m[3]:.0f}")
    for dist in (.75,.8,.85):
        a,b=D[r,'year',0,dist],D[r,'ever',0,dist]; print(f"  within {100-100*dist:.0f}%: {yr(a['equity']):.2f} -> {yr(b['equity']):.2f} ({yr(b['equity'])-yr(a['equity']):+.2f}); after tax {a['post']:.2f} -> {b['post']:.2f}; fall {fall(a['equity']):.1f} -> {fall(b['equity']):.1f}")
