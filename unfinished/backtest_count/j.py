import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
q=pickle.load(open(W+'page_read.pkl','rb')); d=q['dates']; lg=pd.read_parquet(S+'rel/nse_long_close.parquet'); ea=pd.read_parquet(S+'rel/nse_early_close.parquet'); lg.index=pd.DatetimeIndex(lg.index); ea.index=pd.DatetimeIndex(ea.index)
N=0
for t in q['trades']:
    a,b=d[t[2]],(d[t[6]] if t[6] else d[-1]); c=t[0]
    if b<pd.Timestamp('2008-01-02') or a>pd.Timestamp('2010-01-31') or c not in lg or a<lg.index[0]: continue
    try: x=lg[c].asof(b)/lg[c].asof(a)-1
    except Exception as e: continue
    N+=1
    if abs(x-t[9])>.01: print(c,a.date(),b.date(),'page',round(t[9],3),'long file alone',round(x,3),'early alone',round(ea[c].asof(b)/ea[c].asof(a)-1,3) if c in ea and b<=ea.index[-1] else None)
print('trades compared',N)
