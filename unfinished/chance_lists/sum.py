import pickle,sys,numpy as np,pandas as pd
R=pickle.load(open('/tmp/claude-0/s/023438141657/scratchpad/f3/'+sys.argv[1]+'.pkl','rb')); P=lambda x:100*(np.prod(1+x,axis=-1)-1)
def per(f):
    y=sorted({d.year for d in f}); o=[(str(t),t,t) for t in y if t>f[0].year or f[0].month<3]; return [('2010-2017',2010,2017),('2018-2021',2018,2021),('2022-2025',2022,2025),('whole',0,9999)]+o
for rule in ('january','until december'):
    days=[k[2] for k in R if k[1]==rule]; print('\n##',sys.argv[1],rule,'review days',days)
    f=R[next(k for k in R if k[1]==rule)]['fills']; rows=[]
    for n,a,b in per(f):
        o=[n]; B=[];E=[];T=[]
        for e in days:
            r=R[next(k for k in R if k[1]==rule and k[2]==e)]; end=pd.DatetimeIndex(r['ends']); c=[i for i,d in enumerate(end) if a<=(d-pd.Timedelta(days=12)).year<=b]
            if not c: continue
            L=P(r['lists'][:,c]); B.append(100*(L<P(r['rule'][c])).mean()); E.append(100*(L<P(r['equal'][c])).mean()); T.append(100*(P(r['site'][:,c])<P(r['rule'][c])).mean())
            if e==0: m=len(c); pct=lambda v:100*((1+v/100)**(12/m)-1) if m>12 else v; o+=[m,round(pct(P(r['rule'][c])),1),*[round(pct(q),1) for q in np.percentile(L,[5,50,95])],round(pct(P(r['equal'][c])),1)]
        if B: rows.append(o+[round(B[0],1),round(np.mean(B),1),' '.join(f'{x:.0f}' for x in B),round(E[0],1),round(np.mean(E),1),round(T[0],1)])
    print(pd.DataFrame(rows,columns=['period','months','rule','5','middle','95','rule, equal parts','beats','mean of days','each day','equal parts beats','mean','site way']).to_string(index=False))
