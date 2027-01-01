import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
K=np.load(W+'K.npy'); K2=np.where(abs(K)==2,K,0)
def pr(nm,r):
    a=stats(r); b=stats(r,'2009-12-31'); c=stats(r['V'].loc[:'2009-12-31']); w=r['waited']; print(f'{nm:26s}',*[float(x) if not isinstance(x,str) else x for x in a],'since 2010',float(b[0]),'before',float(c[0]),'closed',len(r['trades']),'waited',sum(x[0]=='purchase' for x in w),sum(x[0]=='sale' for x in w),flush=True)
B=dict(maxgap=30,part=True,lab='page',listday='first')
if __name__=='__main__':
    for nm,kw in [('locks',dict(lock=K)),('locks, my labels',dict(lock=K,lab='now')),('one price',dict(lock=K2)),('free',{}),('dec locks',dict(lock=K,keep=40,exit200=False)),('dec free',dict(keep=40,exit200=False)),('no cap 15%',dict(lock=K,capacity=9)),('buy 5% of today',dict(lock=K,buyrule='x')),('signal list',dict(lock=K,listday='signal')),('fill list',dict(lock=K,listday='fill')),('same-day deal',dict(lock=K,lag=0)),('0.3% always',dict(lock=K,oldcost=False)),('1/99 pulled',dict(lock=K,pull=(.01,.99))),('holes allowed',dict(lock=K,maxgap=None)),('no sector limit',dict(lock=K,seccap=20))]:
        r=run(**{**B,**kw}); pr(nm,r); pickle.dump(r,open(W+f'g_{nm.replace(" ","_").replace("/","")}.pkl','wb'))
