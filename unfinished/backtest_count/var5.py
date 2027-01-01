import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
K=np.load(W+'K.npy'); K2=np.where(abs(K)==2,K,0)
for nm,kw in [('v4 free',dict()),('v4 locks',dict(lock=K)),('v4 locks early labels',dict(lock=K,lab='pre')),('v4 locks page labels',dict(lock=K,lab='page')),('v4 free page labels',dict(lab='page')),('v4 free early labels',dict(lab='pre')),('v4 buy silent',dict(lock=K,sigday=False)),('v4 one price',dict(lock=K2)),('v4 dec',dict(lock=K,keep=40,exit200=False)),('v4 dec free',dict(keep=40,exit200=False))]:
    r=run(maxgap=30,**kw); a=stats(r); b=stats(r,'2009-12-31'); w=r['waited']; print(f'{nm:22s}',a,'since 2010',b[0],'closed',len(r['trades']),'waited',sum(x[0]=='purchase' for x in w),sum(x[0]=='sale' for x in w))
    pickle.dump(r,open(W+f'r_{nm.replace(" ","_")}.pkl','wb'))
