import sys,os,pickle,collections
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
import numpy as np,pandas as pd
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500'); a=ac.run(p,settings.read('1').rules)
W=[(w[0],p.cols[w[1]],p.dates[w[2]+1],p.dates[w[3]],int(p.lock[w[2]+1,w[1]]),round(w[4]*100,2)) for w in a.waits if w[0] in('sale','purchase')]
pickle.dump(W,open(S+'bt_work/v2/w61.pkl','wb')); print(len(W),collections.Counter(abs(x[4]) for x in W),collections.Counter((x[0],x[4]) for x in W))
