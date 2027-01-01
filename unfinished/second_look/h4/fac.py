import json,pandas as pd,glob,re
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
L={}
for f in sorted(glob.glob('t/*.json')+glob.glob('t2/*.json')):
    j=json.load(open(f)); t=j.get('co')
    if j.get('DATA') and j['DATA'].get(t): L[t]=j
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',list(L))],columns=['date','symbol','series','close','mkt'])
for t,j in L.items():
    D=j['DATA'][t];W=j['W'][t]; d0=pd.Timestamp(D['d0']); P=pd.Series({d0+pd.Timedelta(days=x[0]):x[1] for x in D['px'] if x[1]})
    r=raw[(raw.symbol==t)&(raw.mkt=='N')&raw.series.isin(['EQ','BE','BZ','SM','ST','SZ'])].sort_values('date').drop_duplicates('date').set_index('date').close
    k=P.index.intersection(r.index)
    if len(k)<3: continue
    f=(P[k]/r[k]); g=f.pct_change(); st=[(str(d.date()),round(1/(1+v) if v>-1 else 0,3)) for d,v in g.items() if abs(v)>.02 and r[d]>3]
    nd=[n[0] for n in W.get('notes',[]) if '×' in n[2]]
    miss=[s for s in st if not any(abs((pd.Timestamp(s[0])-pd.Timestamp(n)).days)<=6 for n in nd)]
    if miss: print(t,'steps without a note',miss[:8],'| notes',nd,'|',W.get('checks'))
