from base import *
def num(s):
    s=s.replace('−','-').replace('+','').replace('%','').replace('⁠','').replace(',','').strip()
    try: return float(s)
    except: return None
T=json.load(open('indices_tables.json')); a=idx(); P=a.pivot(index='date',columns='key',values='close'); 
last=a[a.date=='2027-01-01'].set_index('key')
print([c for c in T[0]['rows'][0]])
def norm(n): 
    n=n.lower(); n=re.sub(r'[*†]','',n); n=n.replace('nifty','').replace('&','').replace(' and ',' '); n=re.sub(r'\(.*?\)','',n); return re.sub(r'[^a-z0-9]','',n)
km={norm(k.replace('_',' ')):k for k in P.columns}
al={'healthcare':'nifty_healthcare_index'}
ok=0;un=[];bad=[]
spans=[('2026-01-01',1),('2026-07-01',2),('2026-10-01',3),('2026-12-01',4)]
for w in T[0]['rows'][1:]:
    n=norm(w[0]); k=al.get(n) or km.get(n)
    if not k:
        c=[v for q,v in km.items() if n and (q.startswith(n) or n in q)]
        # try by value match
        k=[v for v in P.columns if last.pb.get(v)==num(w[7]) and (last.pe.get(v)==num(w[6]) or pd.isna(last.pe.get(v)) or abs(last.pe.get(v)-(num(w[6]) or 0))<.06)]
        k=k[0] if len(k)>=1 else None
    if not k: un.append(w[0]); continue
    ok+=1; s=P[k]
    fd=s.first_valid_index()
    for d,i in spans:
        v=num(w[i]); e=round((s.iloc[-1]/s.loc[d]-1)*100,1) if pd.notna(s.loc[d]) else None
        if (v is None)!=(e is None) or (v is not None and abs(v-e)>0.11): bad.append((w[0],k,d,v,e))
    e=(s.iloc[-1]/s['2026-01-01':].max()-1)*100; v=num(w[5])
    if v is not None and abs(v-e)>0.11: bad.append((w[0],'high',v,round(e,1)))
    for i,c in ((6,'pe'),(7,'pb'),(8,'div_yield')):
        v=num(w[i]); e=last[c].get(k)
        if v is None and pd.notna(e) or v is not None and abs(v-e)>0.06: bad.append((w[0],c,v,e))
    try: 
        fdp=pd.to_datetime(w[9]); 
        if fdp!=fd: bad.append((w[0],'first',w[9],str(fd.date())))
    except Exception: pass
print(ok,'un',un); print(len(bad)); [print(x) for x in bad[:60]]
