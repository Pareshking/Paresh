import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
K=np.load(W+'K.npy'); r=run(maxgap=30,lock=K)
d=json.load(open(R+'data/backtest_page.json'))
def rk(mo,names,pull='sd'):
    e=[e for e in ENDS if str(D[e])[:7]==mo][0]; s=e-1; sc,q=scores(e,1,M[e],pull); sc=np.where(hole(s)>30,np.nan,sc) if D[e]<pd.Timestamp('2010-01-01') else sc
    held=[C.index(c) for c,_ in r['books'][[x for x in ENDS if x<e][-1]]] if any(x<e and x in r['books'] for x in ENDS) else []
    pb=np.isfinite(sc)&(q['px']>=.8*q['hi'])&(q['px']>E50[s]); pool=pb.copy()
    for j in held:
        if M[e,j] and np.isfinite(sc[j]) and X[s,j]>=.8*q['hi'][j] and not(X[s,j]<=E200[s,j] and X[s,j]<=E50[s,j]): pool[j]=True
    o=np.argsort(-np.where(pool,sc,-9)); pl={j:i+1 for i,j in enumerate(o[:pool.sum()])}
    print(mo,'passers',pb.sum(),'pool',pool.sum(),'held',len(held))
    for n in names:
        j=C.index(n); print('  ',n,'member',M[e,j],'px/hi',round(X[s,j]/q['hi'][j],4),'px/e50',round(X[s,j]/E50[s,j],4),'e200',round(X[s,j]/E200[s,j],4),'score',round(sc[j],4),'place',pl.get(j),'hole',hole(s)[j],'allc',q['allc'][j],'sh',q['sh'][:,j].round(3),'sec',sec[j],'lock day',K[e,j],'held',j in held)
    from collections import Counter
    print('   sectors held after',Counter(sec[C.index(c)] for c,_ in r['books'][e]).most_common(4))
