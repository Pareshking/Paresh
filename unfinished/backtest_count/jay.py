import sys,os
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
import numpy as np
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500'); c=list(p.cols); O=ac._Run.review; B=ac._Run.buy
days={'2008-07-31','2000-03-31','2013-06-28','2015-07-31','2015-08-31','2023-01-31'}
def review(self,m):
    O(self,m); t=int(self.fill[m])
    if str(p.dates[t].date()) in days: print(p.dates[t].date(),'cash',round(self.cash,4),'stuck sales',{c[j]:round(self.units[j]*self.price[t,j],4) for j in self.sells},'waiting',[(c[b.share],b.waits_for,round(b.part,4),b.place) for b in self.buys])
def buy(self,b,d):
    k=self.cash; B(self,b,d)
    if str(p.dates[self.fill[self.m]].date()) in days: print('   ',p.dates[d].date(),c[b.share],b.waits_for,'asked',round(b.part,4),'cash before',round(k,4),'after',round(self.cash,4))
ac._Run.review=review; ac._Run.buy=buy; a=ac.run(p,settings.read('1').rules)
