from base import *
import time; t=time.time()
b=Base('new'); print(b.px.shape,b.d[0],b.d[-1],time.time()-t)
e=b.ends(); print(len(e),b.d[e[0]],b.d[e[-1]])
n=pd.Series(b.M.sum(1),b.d); print(n.groupby(n.index.year).agg(['min','max'])); k=pd.Series((b.M&b.fresh).sum(1),b.d); print(k.groupby(k.index.year).agg(['min','max']).T.to_string())
# twins among members
lr=b.px.pct_change(fill_method=None); import collections
g=collections.defaultdict(list)
for j,c in enumerate(b.c):
    x=b.P[:,j]; x=x[np.isfinite(x)][-200:]; g[(len(x),round(float(x.sum()),3),round(float(x[-1]),4))].append(c)
tw=[v for v in g.values() if len(v)>1]; print(len(tw),tw[:60])
ind=[v for v in tw if (b.M[:,[b.c.index(c) for c in v]].sum(1)>1).any()]; print('both member at once',ind)
