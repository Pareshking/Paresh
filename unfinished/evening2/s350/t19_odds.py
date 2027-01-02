from base import *
from t6_sectors import labels
import collections
b=Base('new'); x=b.ix0[:'2027-01-01']; v=x.to_numpy(float); T=len(v); lr=pd.Series(np.log(v)).diff(); rk=lr.rolling(21).std().expanding(252).rank(pct=True); 
for n in (63,252):
    z=np.array([v[i+1:i+1+n].min()/v[i]-1 if i+n<T else np.nan for i in range(T)]); y=np.where(np.isfinite(z)&rk.notna().to_numpy(),(z<=-.1)*100.,np.nan); pg(f'calm so far, 10% fall within {n}',gap((rk<=.2).to_numpy(),y,x.index,504))
# the largest sector among the 50 strongest around the peak of 2000
lab=labels(b,'time'); F=b.F; vol=pd.DataFrame(np.diff(np.log(np.where(b.fresh,F,np.nan)),axis=0,prepend=np.nan)).rolling(252,min_periods=200).std().to_numpy()
for i in b.ends('1999-09-01','2000-09-30'):
    who=b.M[i]&b.fresh[i]&b.fresh[i-252]; s=[np.where(who,(F[i]/F[i-k]-1)/vol[i],np.nan) for k in (126,252)]; z=sum(pd.Series(q).rank().to_numpy() for q in s); z=np.where(np.isfinite(z),z,-1); top=np.argsort(-z,kind='stable')[:50]; print(b.d[i].date(),collections.Counter(lab[top]).most_common(2),end='; ')
print()
# costly shares after lower profit: market value over the four quarters before
cap=np.load(W+'cap.npy'); r=pd.read_pickle(W+'react.pkl'); p=pd.read_csv(R+'/data/reference/screener_quarters.csv',parse_dates=['quarter_end'],usecols=['symbol','quarter_end','net_profit']).dropna().drop_duplicates(['symbol','quarter_end']).pivot(index='quarter_end',columns='symbol',values='net_profit').sort_index(); p=p[p.index.month.isin([3,6,9,12])]; ttm=p.shift().rolling(4).sum(); dn=(p<p.shift(4)).where(p.notna()&p.shift(4).notna()).astype(float); o=[]
for q,g in r.groupby('quarter_end'):
    if q not in p.index: continue
    g=g[g.share.isin(p.columns)]; t=ttm.loc[q,g.share].to_numpy(); d=dn.loc[q,g.share].to_numpy(); c=cap[g.i.to_numpy()-1,g.j.to_numpy()]; k=(t>0)&np.isfinite(c)&(d==1); 
    if k.sum()<60: continue
    pe=pd.Series(c[k]/t[k]).rank(pct=True).to_numpy(); m=g.move.to_numpy()[k]; o.append((q,m[pe>.8].mean(),m[pe<=.2].mean(),k.sum()))
o=pd.DataFrame(o,columns=['q','dear','cheap','n']); d=o.dear-o.cheap; print(o.round(1).to_string()); print('profit fell: dearest fifth %.2f cheapest %.2f gap %.2f +- %.2f, seasons %d'%(o.dear.mean(),o.cheap.mean(),d.mean(),2.3*d.std(ddof=1)/len(d)**.5,len(d)))
