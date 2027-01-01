import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from h1 import *
import h1
mm.PLACEALL=True
wt612=np.array([0,0,.5,0,.5])
for nm,kw in [('30 shares own scores',dict(N=30,keep=135,seccap=12)),('6-12, within 10%',dict(wt=wt612,hi_buy=.9)),('10 sh, place 20, 50-day',dict(N=10,keep=20,seccap=4,exit200=False)),('10 sh, cap 25%',dict(N=10,keep=20,seccap=4,exit200=False,capacity=.25)),('December',dict(keep=40,exit200=False))]:
    r=run(**{**B,'lock':K,**kw}); v=r['V']; print(nm.ljust(26),*map(str,stats(r)),'since 2010',stats(r,'2009-12-31')[0],'sold',len(r['trades']),flush=True)
    pickle.dump(r,open(W+'h2_'+nm[:4].strip()+str(kw.get('capacity',''))+'.pkl','wb'))
