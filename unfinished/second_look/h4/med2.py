import json,statistics as st,pandas as pd,numpy as np
S=json.load(open('sh.json'))
C=pd.read_csv('../site/data/reference/nse_classification.csv');print(C.columns.tolist())
sy,sc=C.columns[0],C.columns[2]
sec=dict(zip(C[sy],C[sc])); mac=dict(zip(C[sy],C[C.columns[1]]))
M=json.load(open('../site/data/membership_history.json'))['indices']['nifty_total_market']
def members(d):
    m=set(M['baseline']['symbols'])
    for c in M['changes']:
        if c['date']<=d: m|=set(c.get('added',[]));m-=set(c.get('removed',[]))
    return m
px=pd.read_parquet('../files/screener_prices.parquet'); cl=px.xs('Close',axis=1,level=1); cl.index=pd.to_datetime(cl.index)
def med(s,col,d):
    now={k for k in S}
    a=[S[k][col] for k in now if s in (sec.get(k),mac.get(k)) and S[k][col] is not None]
    m=members(d); p=cl[:d].iloc[-1]; q=cl.ffill(limit=5).iloc[-1]; r={}
    for k in m:
        if s in(sec.get(k),mac.get(k)):
            if k in S and S[k][col] is not None: r[k]=S[k][col]
            elif k in cl.columns and p[k]>0 and q[k]>0: r[k]=(q[k]/p[k]-1)*100
            else: r[k]=None
    v=[x for x in r.values() if x is not None]
    print(s,d,'today',round(st.median(a),2),len(a),'| then',round(st.median(v),2),len(v),'missing',[k for k,x in r.items() if x is None],'left since',sorted(set(r)-now)[:12])
for s in ['Healthcare','Oil, Gas & Consumable Fuels','Oil Gas & Consumable Fuels','Fast Moving Consumer Goods','Automobile and Auto Components','Financial Services','Information Technology']:
    if s in set(sec.values())|set(mac.values()): med(s,6,'2026-07-01');med(s,7,'2026-01-01')
