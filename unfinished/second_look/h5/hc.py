import pandas as pd,json,numpy as np
S=pd.read_parquet('files/screener_prices.parquet').xs('Close',axis=1,level=1); L=pd.read_parquet('files/nse_long_close.parquet')
m=json.load(open('site/data/membership_history.json'))['indices']['nifty_total_market']
def mem(d):
    s=set(m['baseline']['symbols'])
    for c in sorted(m['changes'],key=lambda c:c['date']):
        if c['date']<=d: s=(s-set(c['removed']))|set(c['added'])
    return s
k=pd.read_csv('site/data/reference/nse_classification.csv'); print(k.columns.tolist()); 
col=[c for c in k.columns if 'ector' in c][0]; sec=dict(zip(k[[c for c in k.columns if c.lower().startswith('sym')][0]],k[col]))
r=pd.read_parquet('files/rankings.parquet'); rs=dict(zip(r.Symbol,r.Industry))
z=pd.Timestamp('2027-01-01')
for a in('2026-07-01','2026-01-01'):
    M=mem(a); H=[c for c in M if 'ealth' in str(sec.get(c,rs.get(c)))]; v={}
    for c in H:
        P=S if c in S.columns else L if c in L.columns else None
        if P is None: print('no price',c); continue
        p0=P[c].loc[:a].dropna(); p1=P[c].loc[:z].dropna(); v[c]=(p1.iloc[-1]/p0.iloc[-1]-1)*100
    v=pd.Series(v).sort_values(); n=len(v); print(a,n,'median',round(v.median(),2)); print(v.iloc[n//2-3:n//2+4].round(2).to_dict()); print('left',[c for c in H if c not in rs])
    print('without those that left',round(v[[c in rs for c in v.index]].median(),2), 'without DIVISLAB', round(v.drop('DIVISLAB').median(),2))
v=None
for a,lab in(('2026-07-01','6m'),('2026-01-01','12m')):
    M=mem(a); res={};gone=[]
    for c in M:
        P=S if c in S.columns else L if c in L.columns else None
        p0=P[c].loc[:a].dropna(); p1=P[c].loc[:z].dropna(); res[c]=(p1.iloc[-1]/p0.iloc[-1]-1)*100
        if p1.index[-1]<z: gone.append((c,str(p1.index[-1].date()),round(res[c],1),sec.get(c)))
    res=pd.Series(res); print(lab,len(res),round(res.median(),3),'gone',gone); x=res.drop([g[0] for g in gone]); print('without gone',round(x.median(),3), 'sorted mid',res.sort_values().iloc[370:380].round(2).tolist())
