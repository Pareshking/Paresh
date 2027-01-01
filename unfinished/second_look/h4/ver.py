import pandas as pd,numpy as np,json,glob,os,re,warnings
warnings.filterwarnings('ignore')
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
c=pd.read_parquet(A+'/files/nse_closes.parquet');sp=pd.read_parquet(A+'/files/screener_prices.parquet');sc=sp.xs('Close',axis=1,level=1);lc=pd.read_parquet(A+'/files/nse_long_close.parquet')
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('date','>=',pd.Timestamp('2025-06-01'))]); raw=raw[raw.mkt=='N']
caps=pd.read_csv(A+'/site/data/nse_market_caps.csv').set_index('Symbol').MarketCap
last=pd.Timestamp('2027-01-01')
def ser(t):
    for n,d in (('c',c),('s',sc),('l',lc)):
        if t in d and d[t].notna().any(): yield n,d[t].dropna()
bm={}
out=[]
def bad(t,what,page,mine,src=''): out.append((t,what,page,mine,src)); print(t,'|',what,'| page',page,'| mine',mine,src)
def num(s): 
    m=re.search(r'−?\d[\d,]*\.?\d*',s); return float(m.group(0).replace(',','').replace('−','-')) if m else None
F=sorted(glob.glob(A+'/h4/t/*.json')+glob.glob(A+'/h4/t2/*.json'))
print(len(F))
for f in F:
    j=json.load(open(f))
    if not j or not j.get('co') : print(f,'none',str(j)[:200]);continue
    t=j['co'];D=j['DATA'].get(t);W=j['W'].get(t)
    if not D or not W: print(t,'no D/W',list(j));continue
    px=D.get('px') or []; d0=pd.Timestamp(D['d0']); P=pd.Series({d0+pd.Timedelta(days=x[0]):x[1] for x in px if x[1] is not None})
    r=raw[raw.symbol==t].sort_values('date'); r=r[r.series.isin(['EQ','BE','BZ','SM','ST','SZ'])].drop_duplicates('date',keep='last').set_index('date')
    S0=dict(ser(t)); S={}
    ev=[(pd.Timestamp(n[0]),float(re.search(r'× ([\d.]*\d)',n[2]).group(1)) if re.search(r'× ([\d.]*\d)',n[2]) else None,n[2][:90]) for n in W.get('notes',[])]
    for n,s in S0.items():
        s=s.astype(float).copy(); rr=s.pct_change()
        for d,fa,txt in ev:
            if fa is None or d<=s.index[0] or d>s.index[-1]: continue
            k=s.index[s.index>=d][0]; jr=1+rr[k]
            if n!='s' or abs(jr/fa-1)<.25:
                if abs(jr/fa-1)>.25: 
                    if abs(jr-1)>.25 or fa<.75: bad(t,'action vs raw jump',(str(d.date()),fa,txt),round(jr,3),n); 
                    continue
                s[s.index<k]*=fa
        S[n]=s
        for k,v in s.pct_change().items():
            if abs(v)>.28 and k>pd.Timestamp('2024-10-01'): bad(t,'jump without an action','',(str(k.date()),round(v,3)),n)
    if 0:
        pass
    m=re.search(r'closed at ₹([\d,.]+\d)\. <span>([−+]?[\d.]+%|[^<]*)',W.get('h1') or '')
    print('##',t,re.sub('<[^>]+>','',W.get('h1') or ''),'| first',P.index[0].date() if len(P) else None,len(P))
    if m and S0 and len(next(iter(S0.values())))>1:
        q=next(iter(S0.values())); r1=q.iloc[-1]; r0=q.iloc[-2]
        if abs(num(m.group(1))/r1-1)>.0006: bad(t,'h1 close',m.group(1),(r1,str(q.index[-1].date())))
        ch=(r1/r0-1)*100
        if '%' in m.group(2) and abs(num(m.group(2))-ch)>.051: bad(t,'day change',m.group(2),round(ch,2),'raw prev_close')
    # returns
    for n,s in S.items():
        if s.index[-1]<last: continue
        for p in D.get('per') or []:
            b=s[s.index<=pd.Timestamp(p[1])]
            if not len(b) or p[2] is None: continue
            v=(s.iloc[-1]/b.iloc[-1]-1)*100
            if abs(v-p[2])>.3: bad(t,f'{p[0]}m return',p[1]+' '+str(p[2]),round(v,2),n+' '+str(b.index[-1].date()))
            w=s[s.index>=b.index[-1]]; dd=(w/w.cummax()-1).min()*100
            if p[7] is not None and abs(dd-p[7])>.3: bad(t,f'{p[0]}m deepest fall',p[7],round(dd,2),n)
        if D.get('hi'):
            w=s[s.index>=last-pd.DateOffset(years=1)]
            if abs(w.max()/D['hi'][0]-1)>.0015 or str(w.idxmax().date())!=D['hi'][1]: bad(t,'1y high',D['hi'],(round(w.max(),2),str(w.idxmax().date())),n)
        if D.get('ath'):
            if s.max()>D['ath'][0]*1.0015: bad(t,'all-time high',D['ath'],(round(s.max(),2),str(s.idxmax().date())),n)
        if D.get('ordinary'):
            o=(s.pct_change().abs()*100)[s.index>last-pd.DateOffset(years=1)].median()
            if abs(o-D['ordinary'][0])>.12: bad(t,'ordinary day',D['ordinary'],round(o,2),n)
        if D.get('e50'):
            e=s.ewm(span=50,adjust=False).mean().iloc[-1]; 
            if abs(e/D['e50']-1)>.01: bad(t,'50 avg',D['e50'],round(e,2),n)
        if D.get('e200'):
            e=s.ewm(span=200,adjust=False).mean().iloc[-1]; 
            if abs(e/D['e200']-1)>.015 and len(s)>700: bad(t,'200 avg',D['e200'],round(e,2),n)
    if D.get('cap') and t in caps and abs(D['cap']*1e7/caps[t]-1)>.005: bad(t,'cap',D['cap'],caps[t]/1e7)
    if D.get('use') and D['use'][0] and len(r)>30:
        v=r.value.tail(20).median()/1e7
        if abs(v/D['use'][0]-1)>.6: bad(t,'traded a day',D['use'],round(v,3))
    if len(P)>1 and S:   # chart points vs closes
        s=next(iter(S.values())); k=P.index.intersection(s.index); z=(P[k]/s[k]-1).abs()
        if z.max()>.003: bad(t,'chart points',f'{(z>.003).sum()} of {len(k)} differ, worst {z.idxmax().date()} {P[z.idxmax()]}',s[z.idxmax()],list(S)[0])
pd.DataFrame(out).to_csv(A+'/h4/ver.csv',index=False)
