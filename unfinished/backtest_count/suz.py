import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
K=np.load(W+'K.npy'); b=pd.read_pickle(W+'late_bars.pkl')
for c,a,z in [('SUZLON','2022-01-27','2022-02-08'),('FKONCO','2008-06-25','2008-07-08')]:
    x=b[(b.col==c)&(b.date>=a)&(b.date<=z)][['date','series','close','prev_close','high','low','volume']].copy(); x['pct']=(x.close/x.prev_close-1)*100; x['lock']=[K[D.get_loc(t),C.index(c)] for t in x.date]; print(c); print(x.round(2).to_string())
