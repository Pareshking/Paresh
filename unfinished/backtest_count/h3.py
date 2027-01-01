import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
import mine3 as mm
from mine3 import *
B=dict(maxgap=30,part=True,lab='page',listday='first'); K=np.load(W+'K.npy')
for cap in (None,.05):
    mm.RCAP=cap; r=run(**{**B,'lock':K,'N':30,'keep':135,'seccap':12}); print('30 shares, most at a reset',cap,*map(str,stats(r)),'since 2010',stats(r,'2009-12-31')[0],len(r['trades']),flush=True)
    bk=[len(x) for x in r['books'].values()]; print('reviews with under 30 held',sum(x<30 for x in bk),'of',len(bk))
pickle.dump(r,open(W+'h3.pkl','wb'))
