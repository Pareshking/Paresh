from lib import *
raw=pd.read_pickle('raw24.pkl'); raw=raw[raw.series.isin(['EQ','BE','BZ'])]
# stitch names: symbol map via name list is hard: use L/S vs raw where symbol same
X=raw.sort_values(['symbol','date','series']).drop_duplicates(['symbol','date']).pivot(index='date',columns='symbol',values='close')
rank=set(r.Symbol)|set(r1.Symbol)|set(rn.Symbol)
P=S[S.index>='2024-09-30']
al=[s for s in P.columns if s in X and s in rank]
x=X[al].reindex(P.index); p=P[al].where(x.notna())
def chg(d): return d.apply(lambda s: s.dropna().pct_change())
cx=chg(x);cp=chg(p)
df=((cx-cp)*100).stack(); df=df[df.abs()>.05]
nm={}
for R in (rn,r1,r):
    for s,n in zip(R.Symbol,R['Company Name']): nm[s]=n
d=pd.read_pickle('d212.pkl'); ds=set(d.day)
o=pd.DataFrame({'ex':cx.stack().reindex(df.index)*100,'our':cp.stack().reindex(df.index)*100}).round(2).reset_index(); o.columns=['date','s','ex','our']; o['n']=o.s.map(nm)
o['listed']=[any((d.date==a)&((d.ex-b).abs()<.15)) for a,b in zip(o.date,o.ex)]
print('ranked w/ raw',len(al),'of',len(rank),'diff days',len(o),'listed',o.listed.sum()); print(o[~o.listed].sort_values('date').to_string())
# in 750 last yr
s750=set(r.Symbol); k=o[(o.date>'2026-01-01')&o.s.isin(s750)]; print('750 last year', k.s.nunique(), k[k.listed].s.nunique())
m=d[~d.index.isin([i for i in d.index if any((o.date==d.date[i])&((o.ex-d.ex[i]).abs()<.15))])]; print('in list but not found by me',len(m)); print(m.to_string())
o.to_pickle('odiff.pkl')
