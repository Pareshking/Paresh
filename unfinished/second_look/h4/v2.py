import json,pandas as pd,glob,re,numpy as np
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
T=lambda s: re.sub('<[^>]+>','',s or '')
L={}
for f in sorted(glob.glob('t/*.json')+glob.glob('t2/*.json')):
    j=json.load(open(f)); t=j.get('co')
    if j.get('DATA') and j['DATA'].get(t): L[t]=j
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',list(L)),('date','>=',pd.Timestamp('2025-12-01'))]); raw=raw[raw.mkt=='N'].drop_duplicates(['symbol','date'])
n=lambda s: float(s.replace(',','').replace('−','-').replace('+',''))
fh=[]
for t,j in L.items():
    D=j['DATA'][t];W=j['W'][t]; d0=pd.Timestamp(D['d0']); P=pd.Series({d0+pd.Timedelta(days=x[0]):x[1] for x in D['px'] if x[1]})
    b=T(W.get('back'))
    m=re.search(r'The ([−+\d,]+)% (shrinks|grows) even at the same price: to ([−+\d,]+)% by 15 January and ([−+\d,]+)% by 29 January',b)
    if m and len(P):
        a,x,y=n(m[1]),n(m[3]),n(m[4]); last=P.iloc[-1]
        e=[round((last/P[P.index<=d].iloc[-1]-1)*100,1) for d in ('2026-01-15','2026-01-29')]
        ok=(abs(x)<=abs(a) and abs(y)<=abs(x)) if m[2]=='shrinks' else (abs(x)>=abs(a) and abs(y)>=abs(x))
        if not ok or abs(e[0]-x)>.9 or abs(e[1]-y)>.9 or W.get('stuck') or 'no longer' in T(W.get('h1')): print('BACK',t,T(W['h1'])[:60],m[0],'mine',e)
    if 'first this high' in T(W.get('s1')): fh.append(t)
    if D.get('first') and len(P):
        q=P[P>=P.iloc[-1]-1e-9].index[0]
        if str(q.date())!=D['first'] and abs((q-pd.Timestamp(D['first'])).days)>7: print('FIRST',t,D['first'],'mine',q.date(),'start',P.index[0].date(),W['s1'][:120])
    for r in D.get('rd') or []:
        d=pd.Timestamp(r[2]) if r[2] else None
        if d is not None and d in P.index:
            i=P.index.get_loc(d); mv=(P.iloc[i]/P.iloc[i-1]-1)*100
            if r[3] is not None and abs(mv-r[3])>.15: print('RD',t,r,'mine',round(mv,2))
            if r[1] and len(r[1])>10:
                told=pd.Timestamp(r[1]); nxt=P.index[P.index>=told.normalize()][0]
                exp=nxt if (nxt==told.normalize() and told.hour*60+told.minute<930) else P.index[P.index>told.normalize()][0]
                if exp!=d: print('RD day',t,r,'mine',exp.date())
    u=D.get('use')
    if u and u[0] and u[1]:
        m=re.search(r'grew (?:more than )?(\w+)fold',T(W.get('s12')))
        if m: print('FOLD',t,u,round(u[0]/u[1],1),m[0],T(W['h12']))
    for w in D.get('tr') or []:
        pass
    rr=raw[raw.symbol==t].set_index('date').sort_index().value/1e7
    if D.get('tr') and len(rr)>200:
        mm=rr.groupby(rr.index.strftime('%Y-%m')).median()
        badm=[(a,b0,round(mm[a],2)) for a,b0,*_ in D['tr'] if a in mm.index and a not in('2026-01','2026-12') and b0 and abs(mm[a]/b0-1)>.06]
        if badm: print('TR',t,badm[:5])
    wk=D.get('week') or []
    m=re.search(r'In (all )?(\d+)(?: of (\d+))? weeks it stood below 90th',T(W.get('s5')))
    if m:
        c=sum(1 for x in wk if x[1] is None or x[1]>90); N=len(wk)
        if (m[1] and (c!=N or int(m[2])!=N)) or (not m[1] and (int(m[2])!=c or int(m[3])!=N)): print('WEEK',t,m[0],'mine',c,N)
print('first this high',len(fh),fh)
