import pandas as pd,numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad/'
o=pd.read_parquet(S+'cmp/download/nse_long_close.parquet'); n=pd.read_parquet(S+'audit2/files_new/nse_long_close.parquet'); e=pd.read_parquet(S+'audit2/files_new/nse_early_close.parquet')
for d in (o,n,e): d.index=pd.to_datetime(d.index)
i=o.index.intersection(n.index); c=o.columns.intersection(n.columns); print('cols only old',set(o)-set(n),'only new',set(n)-set(o),len(i))
ro=np.log(o.loc[i,c]).diff(); rn=np.log(n.loc[i,c]).diff()
d=(ro-rn).abs()>2e-3
k=d.sum(); k=k[k>0].sort_values(); print('shares with a changed day',len(k)); 
for s in k.index:
    x=d.index[d[s]]; print(s,len(x),[(str(t.date()),round(float(np.exp(ro.at[t,s])-1)*100,1),round(float(np.exp(rn.at[t,s])-1)*100,1)) for t in x[:3]])
m=o.loc[i,c].isna()!=n.loc[i,c].isna(); print('cells present in one only',int(m.values.sum()), m.sum()[m.sum()>0].to_dict())
# early against old and new over 2008-09
for nm,l in (('old',o),('new',n)):
    b=[x for x in e if x in l]; j=e.index.intersection(l.index); r=(np.log(e.loc[j,b])-np.log(l.loc[j,b])); q=(r.iloc[:].max()-r.min()); q=q[q>0.1].sort_values(ascending=False); print(nm,len(b),len(q),(np.exp(q)-1).round(2).head(40).to_dict())
r=e.pct_change(fill_method=None); big=(r>.6)|(r<-.45); print('early big moves',int(big.values.sum()),big[:'2001'].values.sum())
