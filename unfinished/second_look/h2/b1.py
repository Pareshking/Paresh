from base import *
def num(s):
    s=s.replace('−','-').replace('⁠','').replace('₹','').replace(',','').replace('+','').replace('%','').replace('\u202f','').strip()
    try: return float(s)
    except: return None
T=json.load(open('sectors_tables.json'))
r=pd.read_parquet(F+'rankings.parquet'); byn={re.sub(r"[^a-z0-9]",'',re.sub(r'(ltd\.?|limited)$','',n.lower().replace('&','&').strip())):s for n,s in zip(r['Company Name'],r.Symbol)}
R=r.set_index('Symbol')
rows=[]
for t in T:
    if t['name'].startswith('All companies of'):
        sec=t['name'][17:]; 
        if sec=='Healthcare': print(t['rows'][0],t['rows'][1])
        for w in t['rows'][1:]:
            n=re.sub(r'^on the list:\s*','',w[0]); k=re.sub(r"[^a-z0-9]",'',n.lower()); rows.append([sec,n,byn.get(k)]+w[1:])
d=pd.DataFrame(rows,columns=['sec','name','sym','place','p1d','price','m1','m3','m6','m12','hi','f3','e50','vol','pass'])
print(len(d),'unmatched',d.sym.isna().sum(),d[d.sym.isna()].name.tolist()[:60])
d['rk']=d.place.map(num)
rk=R.reset_index().set_index('Rank').Symbol if 'Rank' in R else None
d['sym2']=d.rk.map(rk); print('sym mismatch',(d.sym.notna()&(d.sym!=d.sym2)).sum())
d['sym']=d.sym2
l=LONG; L=l.iloc[-1]
def rr(s,a): 
    return (L[s]/l[s].loc[a]-1)*100
for c,a in [('m1','2026-12-01'),('m3','2026-10-01'),('m6','2026-07-01'),('m12','2026-01-01')]:
    v=d[c].map(num); e=pd.Series([rr(s,a) for s in d.sym]); q=(v-e).abs(); b=d[(q>0.12)|(v.isna()!=e.isna())]; print(c,'n',v.notna().sum(),'bad',len(b)); print(pd.DataFrame({'s':b.sym,'page':v[b.index],'own':e[b.index].round(2)}).head(25).to_string())
v=d.price.map(num); print('price bad',(abs(v/L[d.sym].values-1)>0.002).sum(), d.price.head(3).tolist())
hi=l.loc['2026-01-01':].max(); v=d.hi.map(num); e=((L/hi-1)*100)[d.sym].values; b=abs(v-e)>0.12; print('hi bad',b.sum()); print(pd.DataFrame({'s':d.sym[b],'p':v[b],'e':e[b]}).head(20).to_string())
e50=((L/l.iloc[-900:].ewm(span=50,adjust=False).mean().iloc[-1]-1)*100)[d.sym].values; v=d.e50.map(num); print(d.e50.head(3).tolist()); b=abs(v-e50)>0.3; print('e50 bad',b.sum()); print(pd.DataFrame({'s':d.sym[b],'p':v[b],'e':e50[b]}).head(20).to_string())
print(d.groupby('vol').size(),d.groupby('pass').size().head(20))
d.to_pickle('sec.pkl')
ex=pd.read_parquet(F+'rankings.parquet'); q=d.p1d.map(num); w=R['Rank (-1M)'].reindex(d.sym).values; print('1 Dec place differs',(q.values!=w).sum()); 
