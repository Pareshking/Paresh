from base import *
a=idx(); P=a.pivot(index='date',columns='key',values='close'); E=a.pivot(index='date',columns='key',values='pe')
km={re.sub('[^a-z0-9]','',k.replace('nifty','')):k for k in P}
for f,d in [('ic.csv','2027-01-01'),('ic_01012026.csv','2026-01-01'),('ic_31122025.csv','2025-12-31'),('ic_26092024.csv','2024-09-26'),('ic_01122026.csv','2026-12-01'),('ic_01102026.csv','2026-10-01'),('ic_01072026.csv','2026-07-01')]:
    try: n=pd.read_csv(f)
    except Exception as e: print(f,e); continue
    c=0;bad=[]
    for i,r in n.iterrows():
        q=re.sub('[^a-z0-9]','',r['Index Name'].lower().replace('nifty','').replace('&','')); k=km.get(q)
        if not k: continue
        c+=1; v=P[k].loc[d]; 
        if abs(v-float(r['Closing Index Value']))>0.02: bad.append((k,v,r['Closing Index Value']))
        try:
            pe=float(r['P/E']); 
            if abs(pe-E[k].loc[d])>0.011: bad.append((k,'pe',E[k].loc[d],pe))
        except ValueError: pass
    print(f,c,len(n),bad[:10])
