"""second count, written apart from t6 and t10: other files, other averages, no shared code but the member lists"""
import pandas as pd,numpy as np,json,sys
from base import Base,NEW,R,W,S,block,show
b=Base('new'); px=b.px.ffill(); px=px[~px.index.duplicated()]; mem=pd.DataFrame(b.M,b.d,b.c); mon=px.groupby(px.index.to_period('M')).tail(1).index; mon=mon[(mon>='1998-08-01')&(mon<='2026-12-25')]
# ---- A. sectors: labels of the time; a plain 200-day average; the middle share of each sector; six-month periods that do not overlap
from t6_sectors import labels
lab=pd.Series(labels(b,'time'),b.c); sma=px.rolling(200,min_periods=200).mean(); hi=(px>sma)
def sec(offset):
    rows=[]; ds=mon[offset::6]
    for a,z in zip(ds[:-1],ds[1:]):
        m=mem.loc[a]; m=m[m].index; m=[c for c in m if lab[c] and np.isfinite(sma.at[a,c])]; r=pd.DataFrame(dict(s=lab[m],h=hi.loc[a,m].astype(float),r=px.loc[z,m]/px.loc[a,m]-1)); g=r.groupby('s').agg(h=('h','mean'),r=('r','median'),n=('r','size')); g=g[g.n>=5]
        if len(g)<8: continue
        t=g.sort_values('h',ascending=False); rows.append((a,(t.r.iloc[:3].mean()-t.r.mean())*100,(t.r.iloc[-3:].mean()-t.r.mean())*100))
    return pd.DataFrame(rows,columns=['d','x','low'])
al=[]
for o in range(6):
    w=sec(o); t=w.x.mean()/(w.x.std(ddof=1)/len(w)**.5); al.append((w.x.mean(),t)); print(f'start {o}: {len(w)} periods of six months, {w.x.mean():+.2f} t {t:.1f}, ahead {np.mean(w.x>0)*100:.0f} in 100; before 2010 {w.x[w.d<"2010"].mean():+.1f}, 2010-17 {w.x[(w.d>="2010")&(w.d<"2018")].mean():+.1f}, since 2018 {w.x[w.d>="2018"].mean():+.1f}; three weakest {w.low.mean():+.1f}')
print('average of the six starts %.2f, t %.1f'%tuple(np.mean(al,0)))
# ---- B. the exchange's own sector indices since 2012: the three furthest above their own 200-day average
h=pd.read_parquet(R+'/data/nse_indices_history.parquet'); h['date']=pd.to_datetime(h.date); K=['nifty_auto','nifty_bank','nifty_fmcg','nifty_it','nifty_media','nifty_metal','nifty_pharma','nifty_realty','nifty_energy','nifty_infrastructure','nifty_psu_bank','nifty_private_bank','nifty_consumer_durables','nifty_oil_gas','nifty_healthcare_index','nifty_financial_services']
x=h[h.key.isin(K)].pivot_table(index='date',columns='key',values='close',aggfunc='last').ffill(); q=x/x.rolling(200,min_periods=200).mean()-1; ms=x.groupby(x.index.to_period('M')).tail(1).index; o=[]
for k,a in enumerate(ms[:-6]):
    z=ms[k+6]; u=q.loc[a].dropna(); u=u[np.isfinite(x.loc[z,u.index])]
    if len(u)<8: continue
    r=x.loc[z,u.index]/x.loc[a,u.index]-1; t=u.sort_values(ascending=False).index[:3]; o.append((a,(r[t].mean()-r.mean())*100))
o=pd.DataFrame(o,columns=['d','x']); show("exchange's sector indices, three furthest above",o.d,o.x,L=12); print('   ahead %.0f in 100'%(np.mean(o.x>0)*100))
# ---- C. results: the exchange's filing times (another list of days), a month's returns in calendar time
rf=pd.read_parquet(R+'/data/reference/nse/results_filed.parquet'); rt=pd.read_csv(R+'/data/results_told.csv',parse_dates=['told']); ixs=pd.Series(b.ix,b.d)
for nm,e in (('told, second list',rt.rename(columns={'symbol':'c','told':'t','quarter':'q'})),('filed with the exchange',rf.rename(columns={'symbol':'c','filed':'t','quarter':'q'}))):
    e['c']=e.c.astype(str); e=e[e.c.isin(px.columns)].dropna(subset=['t']).copy(); e['t']=pd.to_datetime(e.t); e['q']=e.q.astype(str).str[:7]; e=e.sort_values('t').drop_duplicates(['c','q']); aft=(e.t.dt.hour*60+e.t.dt.minute)>=930; day=e.t.dt.normalize()+pd.to_timedelta(aft.astype(int),unit='D'); e['i']=px.index.searchsorted(day); e=e[(e.i>1)&(e.i+62<len(px))]
    P=px.to_numpy(); j=e.c.map({c:k for k,c in enumerate(px.columns)}).to_numpy(); i=e.i.to_numpy(); ok=b.M[i,j]; e,i,j=e[ok].copy(),i[ok],j[ok]; I=ixs.to_numpy(); e['mv']=(P[i,j]/P[i-1,j])/(I[i]/I[i-1])-1; e['nx']=((P[i+61,j]/P[i+1,j])/(I[i+61]/I[i+1])-1)*100
    g=e.groupby('q'); e=e[g.c.transform('size')>=100]; up=e.mv>=.04; dn=e.mv<=-.04; s=e[up].groupby('q').nx.mean()-e[dn].groupby('q').nx.mean(); med=e[up].groupby('q').nx.median()-e[dn].groupby('q').nx.median(); (l,hh),p=block(s,L=4); print(f'{nm}: {len(e)} results, {len(s)} seasons from {s.index[0]}; rose 4% or more against the index less fell 4% or more, next 60 sessions from a day later: {s.mean():+.2f} [{l:+.2f},{hh:+.2f}] p {p:.3f}, ahead in {(s>0).sum()}; middle shares {med.mean():+.2f}; beat the index {np.mean(e.nx[up]>0)*100:.0f} v {np.mean(e.nx[dn]>0)*100:.0f}; first half {s[:len(s)//2].mean():+.1f}, second {s[len(s)//2:].mean():+.1f}; up {up.sum()} down {dn.sum()}')
