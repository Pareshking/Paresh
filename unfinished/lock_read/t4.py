"""December of all ten records and January's books, from my own count. t4.py <git ref> <screener|nse>"""
from mine import *
ref=sys.argv[1]; kind=sys.argv[2]; ren=renames(ref); L=Lists(ref); lab=labels(ref)
P=joined(closes('screener'),ren)
if kind=='nse': N_=joined(closes('nse'),ren); P=N_.join(P[[c for c in P if c not in N_]])
B=json.loads(git(ref,'data/record_books.json')); bm=pd.read_csv(io.BytesIO(git(ref,'data/benchmarks.csv')),parse_dates=['date']).set_index('date').nifty500
S1,F1,S2,F2=map(T,('2026-11-30','2026-12-01','2026-12-30','2026-12-31')); R_=lambda c:ren.get(c,c); res={}
for sys_,R in RULE.items():
    N=R.get('N',20); A=Account(P); key={'recommendation':'shadow'}.get(sys_,sys_); mem=lambda d:{R_(c) for c in L.of(sys_,d)}
    fresh=key not in B or '2026-11' not in B[key]; held=[]; first=None
    if not fresh:
        b=B[key]['2026-11']['book']; per=sorted({r['Period Start'] for r in b}); prev=None
        for a,nx in zip(per,per[1:]+['2026-12-01']):
            held=[R_(r['Symbol']) for r in b if r['Period Start']==a and r['Weight %']>0]
            if prev: A.mark(prev,a)
            A.equal(T(a),held,1/N); first=first or A.reset; A.mark(a,nx); prev=a
        A.reset=first
    q=table(P,S1,mem(S1),R.get('wt','live'),R.get('skip',0),onbefore=False); k,n,pl=choose(q,held,lab,**R)
    dec=dict(kept=k,new=n,sold=[h for h in held if h not in k])
    if fresh: A.v[F1-pd.Timedelta(seconds=1)]=1.; A.equal(F1,n,1/N)
    else: dec['cost']=A.drift(F1,k,n,N,lab)
    w1=A.weights(F1); A.mark(F1,F2); before=A.val(F2); H=list(A.sh)
    live=sys_ in('750','nano','combined','1000'); R2=dict(R,keep=90,exit=200) if live else R
    l2=(lambda c:lab(c,True)) if sys_=='nano' else lab
    q2=table(P,S2,mem(S2),R.get('wt','live'),R.get('skip',0)); k2,n2,pl2=choose(q2,H,l2,**R2); c2=A.drift(F2,k2,n2,N,l2); A.v[F2]=A.val(F2)
    v=pd.Series(A.v).sort_index(); b0=v.iloc[0] if fresh else v.loc[:S1].iloc[-1]; m=(v.loc[F2]/b0-1)*100; m0=(before/b0-1)*100
    ix=(bm.loc[F2]/(bm.loc[F1] if fresh else bm.loc[S1])-1)*100
    res[sys_]=dict(month=m,before_jan_cost=m0,index=ix,dec=dec,jan=dict(kept=k2,new=n2,sold=[h for h in H if h not in k2]),w=A.weights(F2),cash=A.cash/A.val(F2),over=A.over,curve=v,w1=w1)
    print(f"{sys_:17s} Dec {m:8.4f} (before January's costs {m0:8.4f}) index {ix:.4f} | kept {len(k)} new {len(n)} sold {len(dec['sold'])} | JAN kept {len(k2)} new {n2} sold {res[sys_]['jan']['sold']} cash {res[sys_]['cash']*100:.2f}% {A.over or ''}")
pd.to_pickle(res,S+f'lock/mine_{kind}.pkl')
