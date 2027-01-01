"""My own panel: closes joined at the end of 2009, members of each day, sectors. Nothing of src/engine is used."""
import pandas as pd, numpy as np, json, csv
S='/tmp/claude-0/s/023438141657/scratchpad/'; R=S+'p6b/'; W=S+'bt_work/'
E=pd.read_parquet(S+'rel/nse_early_close.parquet').astype('float64'); L=pd.read_parquet(S+'rel/nse_long_close.parquet').astype('float64')
J=pd.Timestamp('2009-12-31')
days=E.index.union(L.index); days.name='date'
cols=sorted(set(E.columns)|set(L.columns))
P={}
odd=[]
for c in cols:
    e=E[c].dropna() if c in E else None; l=L[c].dropna() if c in L else None
    if e is not None and l is not None:
        a=e.loc[:J]; b=l.loc[J:]
        if len(a) and len(b) and a.index[-1]>=pd.Timestamp('2009-11-15'):
            j=a.index[-1]; k=l.loc[:j]
            f=(k.iloc[-1] if len(k) else np.nan)/a.iloc[-1]
            if not np.isfinite(f): odd.append((c,'nof')); continue
            P[c]=pd.concat([a*f,l.loc[j+pd.Timedelta(days=1):]])
        else:
            odd.append((c,str(a.index[-1])[:10],str(l.index[0])[:10])); 
            # early life ended before the end of 2009: early file, then the long file after
            j=a.index[-1]; later=l.loc[j+pd.Timedelta(days=1):]; k=l.loc[:j]
            P[c]=pd.concat([a*((k.iloc[-1]/a.iloc[-1]) if len(k) else 1),later])
    else: P[c]=e if e is not None else l
P=pd.DataFrame(P).reindex(days)
print(P.shape,len(odd),odd[:40])
# members by day: matrix
pos={c:i for i,c in enumerate(P.columns)}
M=np.zeros(P.shape,bool)
names={r['name']:r for r in csv.DictReader(open(R+'nse_index_rebuild/pre2010/names.csv'))}
life={}
for r in csv.DictReader(open(R+'nse_index_rebuild/pre2010/lives.csv')):
    for n in r['names'].split(' | ') if ' | ' in r['names'] else [r['names']]: life[n]=r['company']
miss=set()
ev=sorted(csv.DictReader(open(R+'nse_index_rebuild/pre2010/changes.csv')),key=lambda r:(r['date'],r['action']=='IN'))
def key(n):
    if n in life: return life[n]
    for k,v in life.items():
        if n in k: return v
    miss.add(n)
di=days
for r in ev:
    k=key(r['company'])
    if k is None or k not in pos: miss.add(r['company']); continue
    i=di.searchsorted(pd.Timestamp(r['date'])); M[i:,pos[k]]=(r['action']=='IN')
print('pre2010 names missing',miss)
i10=di.searchsorted(pd.Timestamp('2010-01-01'))
last=set(P.columns[M[i10-1]])
m=json.load(open(R+'data/membership_history.json'))['indices']['nifty_500']
base=set(m['baseline']['symbols'])
print('31 Dec 2009 against 1 Jan 2010 lists', len(last),len(base),last-base,base-last)
M[i10:]=False
for s in base: M[i10:,pos[s]]=True
for c in m['changes']:
    i=di.searchsorted(pd.Timestamp(c['date']))
    for s in c['removed']: M[i:,pos[s]]=False
    for s in c['added']: M[i:,pos[s]]=True
n=M.sum(1); print('members min/max pre, post',n[di.searchsorted(pd.Timestamp('1999-06-01')):i10].min(),n[:i10].max(),n[i10:].min(),n[i10:].max())
P.to_pickle(W+'P.pkl'); np.save(W+'M.npy',M)
# sectors
sec={}
for r in csv.DictReader(open(R+'nse_index_rebuild/pre2010/industry.csv')):
    k=life.get(r['name']); 
    if k: sec.setdefault(k,r['sector'])
ref=pd.read_csv(R+'data/reference/nse_classification.csv'); print(ref.columns.tolist(),len(ref))
tv=pd.read_csv(R+'data/nse_tv_classification.csv'); print(tv.columns.tolist(),len(tv))
import glob
lists={}
for f in sorted(glob.glob(R+'data/indices/*.csv')):
    d=pd.read_csv(f); 
    if 'Industry' in d and 'Symbol' in d:
        for s,i in zip(d['Symbol'],d['Industry']): lists.setdefault(s,i)
print('lists',len(lists), sorted(set(lists.values())))
src={}
out={}
ref_=dict(zip(ref.iloc[:,0],ref['Sector'] if 'Sector' in ref else ref.iloc[:,1]))
for c in P.columns:
    for nm,d in (('list',lists),('ref',ref_),('pre',sec)):
        if c in d and isinstance(d[c],str): out[c]=d[c]; src[c]=nm; break
print(pd.Series(src).value_counts()); ever=P.columns[M.any(0)]; print('no sector',[c for c in ever if c not in out][:200])
json.dump({'sec':out,'src':src,'pre':sec},open(W+'sec.json','w'))
