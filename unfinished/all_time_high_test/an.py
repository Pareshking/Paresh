import pickle,sys,os,numpy as np,pandas as pd
S='/tmp/claude-0/s/023438141657/scratchpad/'; A=pickle.load(open(S+'p7bt_work/res/A_old_old.pkl','rb')); V={k:pickle.load(open(S+f'ath/{k}.pkl','rb')) for k in ('ever','none','year') if os.path.exists(S+f'ath/{k}.pkl')}
if 'year' in V: r='nifty_500:2010-01'; print('base again:',A[r]['a_year'],V['year'][r]['a_year'],'same curve',bool(np.allclose(A[r]['equity'],V['year'][r]['equity'],rtol=1e-12)),len(A[r]['closed']),len(V['year'][r]['closed']))
def yr(e): d=(e.index[-1]-e.index[0]).days/365.25; return 100*((e.iloc[-1]/e.iloc[0])**(1/d)-1)
def fall(e): return 100*(e/e.cummax()-1).min()
def era(e,a,b):
    x=e[:b]; x=x[x.index>=(e[:a].index[-1] if len(e[:a]) else e.index[0])]; return x
def mon(e): return np.log(e.resample('ME').last()).diff().dropna()
rng=np.random.default_rng(7)
def boot(d,n=20000,L=12):
    d=d.to_numpy(); k=len(d); st=rng.integers(0,k,(n,k//L+1)); ix=(st[:,:,None]+np.arange(L)).reshape(n,-1)[:,:k]%k; return 100*(d[ix].mean(1)>0).mean()
for v in ('ever','none'):
    if v not in V: continue
    print('\n==',v,'against the one-year high'); 
    for r in A:
        if r not in V[v]: continue
        a,b=A[r]['equity'],V[v][r]['equity']; assert a.index[0]==b.index[0] and a.index[-1]==b.index[-1]
        d=(mon(b)-mon(a)).dropna(); t=d.mean()/d.std()*len(d)**.5
        c=lambda z:z['closed']; same=len({tuple(map(str,x)) for x in c(A[r])[['Symbol','Entry Date']].itertuples(index=False)}&{tuple(map(str,x)) for x in c(V[v][r])[['Symbol','Entry Date']].itertuples(index=False)})
        print(f"{r:30s} {yr(a):6.2f} -> {yr(b):6.2f} ({yr(b)-yr(a):+5.2f})  fall {fall(a):6.1f} -> {fall(b):6.1f}  trades {A[r]['trades']} -> {V[v][r]['trades']} same buys {same}  t {t:+.2f} ahead in {boot(d):.0f}% of histories; vol {100*mon(a).std()*12**.5:.1f} -> {100*mon(b).std()*12**.5:.1f}")
        if r in ('nifty_500:1999-07','nifty_500:2010-01'):
            for n,x,y in (('1999-2009','1999-06-30','2009-12-31'),('2010-2017','2009-12-31','2017-12-31'),('2018-2026','2017-12-31','2026-11-30')):
                if a.index[0]>pd.Timestamp(y)-pd.DateOffset(years=1): continue
                p,q=era(a,x,y),era(b,x,y); print(f"      {n}: {yr(p):6.2f} -> {yr(q):6.2f} ({yr(q)-yr(p):+5.2f})  fall {fall(p):6.1f} -> {fall(q):6.1f}")
        if r in ('nifty_microcap_250:2021-09','nifty_500:1999-07'):
            g=lambda e:100*(e.groupby(e.index.year).last().pct_change()); z=(g(b)-g(a)).round(1).dropna(); print('      by year, points:',{int(k):float(w) for k,w in z.items()})
