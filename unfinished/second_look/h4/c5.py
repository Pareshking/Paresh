import json,pandas as pd,glob,re
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
c=pd.read_parquet(A+'/files/nse_closes.parquet');sp=pd.read_parquet(A+'/files/screener_prices.parquet').xs('Close',axis=1,level=1);lc=pd.read_parquet(A+'/files/nse_long_close.parquet')
L={}
for f in sorted(glob.glob('t/*.json')+glob.glob('t2/*.json')):
    j=json.load(open(f)); t=j.get('co'); 
    if not j.get('DATA') or not j['DATA'].get(t): print(f,'no data',list(j)[:6]); continue
    L[t]=j
syms=list(L)
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',syms)],columns=['date','symbol','series','close','mkt'])
for t,j in L.items():
    D=j['DATA'][t];W=j['W'][t]; d0=pd.Timestamp(D['d0']); P=pd.Series({d0+pd.Timedelta(days=x[0]):x[1] for x in D['px'] if x[1]})
    r=raw[(raw.symbol==t)&(raw.mkt=='N')&raw.series.isin(['EQ','BE','BZ','SM','ST','SZ'])].sort_values('date').drop_duplicates('date').set_index('date').close
    f=[]
    for n,d in (('c',c),('s',sp),('l',lc)):
        if t in d and d[t].notna().any(): s=d[t].dropna(); f.append(f'{n} {s.index[0].date()} n{len(s)} max{s.max():.1f}@{s.idxmax().date()}')
    ath=D.get('ath')
    begin=P.index[0].date() if len(P) else None
    flag='' 
    if len(r) and begin and pd.Timestamp(begin)>r.index[0]+pd.Timedelta(days=40): flag='SHORTER raw from '+str(r.index[0].date())+f' rawmax {r.max()}@{r.idxmax().date()}'
    print(t,begin,len(P),'ath',ath,'|',' ; '.join(f),'|',flag)
    for n in W.get('notes',[]):
        m=re.search(r'× ([\d.]*\d)',n[2])
        if m and len(P):
            d=pd.Timestamp(n[0]); a=P.index[P.index<d]; b=P.index[P.index>=d]
            if len(a) and len(b) and a[-1] in r.index and b[0] in r.index:
                fac=(P[a[-1]]/r[a[-1]])/(P[b[0]]/r[b[0]])
                if abs(fac/float(m.group(1))-1)>.012: print('   FACTOR',n,'chart factor',round(fac,4))
