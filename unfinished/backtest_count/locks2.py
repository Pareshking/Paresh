import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad/'; W=S+'bt_work/'
P=pd.read_pickle(W+'P.pkl'); D=P.index; C=list(P.columns); pos={c:i for i,c in enumerate(C)}
d=pd.read_pickle(W+'late_bars.pkl'); have=set(d['col'])
print('long columns without bars',[c for c in C if P[c].loc['2010':].notna().any() and c not in have][:50])
d['j']=d['col'].map(pos); d['i']=D.get_indexer(d['date']); d=d[d['i']>=0]
adj=P.to_numpy(); F=P.ffill().to_numpy()
a=adj[d['i'],d['j']]; pa=F[d['i']-1,d['j']]; d['mv']=a/pa-1; d['rmv']=d['close']/d['prev_close']-1
ok=d['mv'].notna()&(d['date']>'2008-01-01'); diff=(d['mv']-d['rmv']).abs()>.005
print('compared',int(ok.sum()),'differ',int((ok&diff).sum()))
e=pd.read_pickle(W+'early_bars.pkl'); e=e[(e['exchange']=='NSE')&(e['date']<'2010-01-01')].copy(); e['j']=e['company'].astype(str).map(pos); e['i']=D.get_indexer(e['date'])
e=e.dropna(subset=['j']); e['j']=e['j'].astype(int); e['mv']=adj[e['i'],e['j']]/F[np.maximum(e['i']-1,0),e['j']]-1
# limit price: the base is the close before, brought to the day's own number of shares
def lock(date,close,high,low,mv):
    base=close/(1+mv); L=np.zeros(len(close),int); y=pd.DatetimeIndex(date)
    eras=[('1997-01-01','1998-07-01',(.10,.07,.05)),('1998-07-01','2000-01-15',(.08,)),('2000-01-15','2000-07-01',(.08,.12)),('2000-07-01','2002-01-01',(.08,.16,.04)),('2002-01-01','2003-01-01',(.02,.04,.05,.08,.10,.20)),('2003-01-01','2030-01-01',(.02,.05,.10,.20))]
    for s,t,bands in eras:
        w=(y>=s)&(y<t)
        for b in bands:
            for sg,edge in ((1,high),(-1,low)):
                lim=base*(1+sg*b); tol=np.maximum(.0501,base*.0004)
                # rounding goes to the inside of the limit, so at most one tick inside it, never outside by more than half a tick
                hit=w&(np.abs(close-edge)<.001)&(np.abs(close-lim)<=tol)&(np.sign(mv)==sg)
                L[hit]=np.where(high[hit]-low[hit]<.001,2,1)*sg
    return L
K=np.zeros(adj.shape,np.int8)
l=lock(e['date'],e['close'].to_numpy(),e['high'].to_numpy(),e['low'].to_numpy(),e['mv'].to_numpy()); w=(e['date']<'2008-01-01').to_numpy(); K[e['i'].to_numpy()[w],e['j'].to_numpy()[w]]=l[w]
q=d[d['date']>='2008-01-01']; l=lock(q['date'],q['close'].to_numpy(),q['high'].to_numpy(),q['low'].to_numpy(),q['mv'].to_numpy()); K[q['i'].to_numpy(),q['j'].to_numpy()]=l
# companies that ended before 2010 have only early bars
w=(e['date']>='2008-01-01').to_numpy()&~e['company'].astype(str).isin(have).to_numpy(); l=lock(e['date'],e['close'].to_numpy(),e['high'].to_numpy(),e['low'].to_numpy(),e['mv'].to_numpy()); K[e['i'].to_numpy()[w],e['j'].to_numpy()[w]]=l[w]
np.save(W+'K.npy',K); print('locked days',{v:int((K==v).sum()) for v in(-2,-1,1,2)},pd.Series((K!=0).sum(1),D).groupby(D.year).sum().to_dict())
