from lib import *
rank=set(r.Symbol)|set(r1.Symbol)|set(rn.Symbol); s750=set(r.Symbol); s1=set(r1.Symbol)
P=L[L.index>='2024-09-27']; X=c
al=[s for s in P.columns if s in X and s in rank]
x=X[al].reindex(P.index); p=P[al].where(x.notna())
chg=lambda d:d.apply(lambda s:s.dropna().pct_change())
cx=chg(x);cp=chg(p); df=((cx-cp)*100).stack(); df=df[df.abs()>.02]
nm={}
for R in (rn,r1,r):
    for s,n in zip(R.Symbol,R['Company Name']): nm[s]=n
d=pd.read_pickle('d212.pkl')
o=pd.DataFrame({'ex':cx.stack().reindex(df.index)*100,'our':cp.stack().reindex(df.index)*100}).round(2).reset_index(); o.columns=['date','s','ex','our']; o['n']=o.s.map(nm); o['u']=['750' if s in s750 else '1000' if s in s1 else 'nano' for s in o.s]
o['listed']=[any((d.date==a)&((d.ex-b).abs()<.16)) for a,b in zip(o.date,o.ex)]
print(len(al),len(o),o.listed.sum(),'total share-days',int(cx.notna().sum().sum())); print(o[~o.listed].sort_values('date').to_string())
m=d[[not any((o.date==d.date[i])&((o.ex-d.ex[i]).abs()<.16)) for i in d.index]]; print('in list, not by me',len(m)); print(m.drop(columns='date').to_string())
b=o[o.listed].merge(d,on='date',suffixes=('','_d')); b=b[(b.ex-b.ex_d).abs()<.16]; print('our differs',b[(b.our-b.our_d).abs()>.11][['date','n','n_d','ex','our','our_d']].to_string())
k=o[(o.date>'2026-01-01')]; print(k.groupby('u').s.nunique(), k[k.listed].groupby('u').s.nunique())
