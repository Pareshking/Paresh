import sys,os,pickle
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True
os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
import numpy as np, pandas as pd
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500'); r=settings.read('1').rules
R=ac._Run(p,r,None,True,1.0,True,False,None,ac.NET); F=R.F; at=R.at
a=R.go(None)
pickle.dump(dict(cols=list(p.cols),dates=p.dates,at=at,fill=R.fill,score=F.score,good=F.good,passes=F.passes,stays=F.stays,keeps=F.keeps,may=F.may,high=F.high,broken=F.broken,e50=p.average(50,at),e200=p.average(200,at),lock=p.lock,
  trades=[(p.cols[t.share],t.asked,t.bought,t.place,t.size,t.waited_for,t.sold,t.why,t.sold_place,t.result) for t in a.trades],waits=[(w[0],p.cols[w[1]],*w[2:]) for w in a.waits],reviews=a.reviews,line=a.line,books=[(b[0],{p.cols[j]:u for j,u in b[1].items()},*b[2:]) for b in a.books]),open(S+'bt_work/page_read.pkl','wb'))
for w in a.waits:
    if w[0] not in('sale','purchase','money'): print(w[0],p.cols[w[1]],p.dates[w[2]].date(),p.dates[w[3]].date(),round(w[4],3))
