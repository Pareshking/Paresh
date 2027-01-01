"""why each share moves: first day its two price lines part, and by how much; neighbours have the same line."""
import pandas as pd, numpy as np
O='out/'
for s,f in (('750','rankings'),('1000','rankings_1000'),('nano','rankings_nano')):
    o,n=[pd.read_parquet(O+f'{t}__{f}.parquet').set_index('Symbol') for t in ('old','new')]; a,b=[pd.read_parquet(O+f'{t}__frame_{s}.parquet') for t in ('old','new')]
    mv=(n.Rank-o.Rank); rows=[]
    for c in a.columns.intersection(b.columns):
        r=(b[c]/a[c]).dropna(); r=r/r.iloc[-1]
        st=r[(r-1).abs()>1e-4]
        if len(st):
            j=r.diff().abs(); days=[(str(d.date()),round(float(r.loc[:d].iloc[-2]/r.loc[d]),4)) for d in j[j>2e-4].index[-3:]]
            w=a.index>=a.index[-1]-pd.DateOffset(months=13)
            rows.append((c,int(o.Rank.get(c,-1)),int(n.Rank.get(c,-1)),int(mv.get(c,0)) if c in mv else None,round(float((b[c].loc[w].iloc[0]/b[c].iloc[-1])/(a[c].loc[w].iloc[0]/a[c].iloc[-1]) if a[c].loc[w].iloc[0]==a[c].loc[w].iloc[0] else np.nan),4),days))
    d=pd.DataFrame(rows,columns=['share','old','new','move','start ratio','last days parting']); inr=d[d.old>0]
    print('\n==',s,'shares whose own price line differs:',len(d),'ranked:',len(inr),'| other movers, largest:',int(mv[~mv.index.isin(d.share)].abs().max()))
    print(inr.reindex(inr.move.abs().sort_values(ascending=False).index).head(16).to_string(index=False))
    for k in (20,40,90):
        x=o.index[o.Rank<=k]; y=n.index[n.Rank<=k]; print('top',k,'places inside that change:',int((o.Rank[x]!=n.Rank.reindex(x)).sum()),end=' ')
