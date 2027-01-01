import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
K=np.load(W+'K.npy'); d=json.load(open(R+'data/backtest_page.json')); me=set(D[e] for e in ENDS)
o=[]
for b in d['buys']:
    c=d['codes'][b[0]]; x=pd.Timestamp(b[1]); 
    if x not in me: e=[D[e] for e in ENDS if D[e]<x][-1]; o.append(('buy',c,str(e.date()),b[1],int(K[D.get_loc(e),C.index(c)]),D.get_loc(x)-D.get_loc(e)))
    if b[2]:
        x=pd.Timestamp(b[2])
        if x not in me: e=[D[e] for e in ENDS if D[e]<x][-1]; o.append(('sell',c,str(e.date()),b[2],int(K[D.get_loc(e),C.index(c)]),D.get_loc(x)-D.get_loc(e)))
q=pd.DataFrame(o,columns=['side','share','due','done','my lock','days']); print(len(q),q.side.value_counts().to_dict()); print(pd.crosstab(q.side,q['my lock'])); print(q.to_string())
q.to_csv(W+'waits_page.csv',index=False)
