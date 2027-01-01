import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
K=np.load(W+'K.npy'); K2=np.where(abs(K)==2,K,0)
for nm,kw in [('v2 free',dict(maxgap=30)),('v2 locks',dict(maxgap=30,lock=K)),('v2 one price',dict(maxgap=30,lock=K2)),('v2 dec',dict(maxgap=30,lock=K,keep=40,exit200=False)),('v2 dec free',dict(maxgap=30,keep=40,exit200=False))]:
    r=run(**kw); a=stats(r); b=stats(r,'2009-12-31'); w=r['waited']; print(f'{nm:16s}',a,'since 2010',b[0],'closed',len(r['trades']),'waited',sum(x[0]=='purchase' for x in w),sum(x[0]=='sale' for x in w))
    pickle.dump(r,open(W+f'r_{nm.replace(" ","_")}.pkl','wb'))
