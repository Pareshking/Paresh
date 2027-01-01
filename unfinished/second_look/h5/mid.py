import pandas as pd,json,numpy as np
C=pd.read_parquet('files/nse_closes.parquet'); S=pd.read_parquet('files/screener_prices.parquet').xs('Close',axis=1,level=1)
L=pd.read_parquet('files/nse_long_close.parquet')
m=json.load(open('site/data/membership_history.json'))['indices']['nifty_total_market']
def mem(d):
    s=set(m['baseline']['symbols'])
    for c in sorted(m['changes'],key=lambda c:c['date']):
        if c['date']<=d: s=(s-set(c['removed']))|set(c['added'])
    return s
r=pd.read_parquet('files/rankings.parquet'); sec=dict(zip(r.Symbol,r.Industry)); print(r.Industry.nunique(), [c for c in r.columns][:49])
z=pd.Timestamp('2027-01-01')
def px(P,c,d): 
    s=P[c].loc[:d].dropna(); return s.iloc[-1] if len(s) and (d-s.index[-1]).days<10 else np.nan
now=set(r.Symbol)
for a in('2026-07-01','2026-01-01'):
    d=pd.Timestamp(a); M=mem(a); print(a,len(M),'in closes',len([x for x in M if x in C.columns]))
    for nm,U in(('members then',M),('today',now)):
        v={}
        for c in U:
            P=S if c in S.columns else (L if c in L.columns else (C if c in C.columns else None))
            if P is None: continue
            s=P[c].loc[d:z].dropna(); 
            if not len(s) : continue
            p0=px(P,c,d); p1=P[c].loc[:z].dropna().iloc[-1]
            if p0==p0: v[c]=p1/p0-1
        v=pd.Series(v); h=v[[sec.get(c)=='Healthcare' for c in v.index]]
        alive=v[[c in C.columns and C[c].loc[z]==C[c].loc[z] for c in v.index]]
        print('  ',nm,len(v),'median',round(v.median()*100,2),'alive only',len(alive),round(alive.median()*100,2),'healthcare',len(h),round(h.median()*100,2),'mean',round(v.mean()*100,2), 'rose',(v>0).mean())
