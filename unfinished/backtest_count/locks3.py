import pandas as pd, numpy as np, csv
S='/tmp/claude-0/s/023438141657/scratchpad/'; R=S+'p6b/'; W=S+'bt_work/'
P=pd.read_pickle(W+'P.pkl'); D=P.index; C=list(P.columns); pos={c:i for i,c in enumerate(C)}; K=np.load(W+'K.npy'); X=P.to_numpy()
nx={}
for r in csv.reader(open(R+'data/reference/nse/symbolchange.csv',encoding='latin1')):
    if len(r)>=4: nx.setdefault(r[1].strip(),[]).append(r[2].strip())
d=pd.read_pickle(W+'late_bars.pkl'); have=set(d['col']); no=[]
for c in C:
    if c in have or not np.isfinite(X[D>='2010-01-01'][:,pos[c]]).any(): continue
    s=c; done=False
    for _ in range(5):
        for t in nx.get(s,[]):
            if t in have: done=t
            s=t
        if done: break
    if done:
        a,b=X[D>='2008-01-01'][:,pos[c]],X[D>='2008-01-01'][:,pos[done]]; same=np.nanmean(np.abs(np.diff(np.log(a))-np.diff(np.log(b)))<.002) if np.isfinite(a*b).any() else None
        w=(D>='2008-01-01')&np.isfinite(X[:,pos[c]]); K[w,pos[c]]=K[w,pos[done]]; print(c,done,same,end='; ')
    else: no.append(c)
print('\nstill without',no); np.save(W+'K.npy',K)
