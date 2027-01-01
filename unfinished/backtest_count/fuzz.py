import sys,os,collections
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.path.insert(0,S+'p6b/tests'); sys.dont_write_bytecode=True
import numpy as np,pandas as pd
import test_own_test_engine as T
from src.engine.owntest import account as ac,panel as pn,settings as st
low=[0]; twice=[]; over=[]; wait=collections.Counter(); got={}
def make(seed,share,runs):
    f=T.Files(seed=seed,share=0.0); rng=np.random.default_rng(seed); L=f.lock
    for j in range(T.N):                      # spells at a limit, as in life: several days in a row
        d=0
        while d<T.ROWS:
            d+=int(rng.geometric(share)); n=int(rng.geometric(1/runs)); L[d:d+n,j]=rng.choice([-2,-1,1,2]); d+=n
    p=pn.Panel(T.prices(),T.membership(),T.SECTORS,levels=lambda n:T.index(),large=lambda n:T.membership(),tables=f,value=T.value); return p
O=ac._Run.orders; B=ac._Run.buy; RV=ac._Run.review
def orders(self,d,c,l):
    o=O(self,d,c,l); low[0]=min(low[0],self.cash)
    k=collections.Counter(b.share for b in self.buys); twice.extend([x for x,n in k.items() if n>1]); return o
def buy(self,b,d):
    before=self.units.get(b.share,0)*self.price[d,b.share]; was=b.share in self.units; n=len(self.waits); B(self,b,d)
    x=self.units.get(b.share,0)*self.price[d,b.share]-before
    if x>b.part+1e-9: over.append((b.share,x,b.part))
    if was and b.waits_for!='money': twice.append(('held already',b.share,b.waits_for))
    wait[b.waits_for]=max(wait[b.waits_for],d-b.asked)
ac._Run.orders=orders; ac._Run.buy=buy
from_to={"from":str(T.FIRST),"to":str(T.LAST+1),"early":"off"}
sets=[{},{"stop":"10"},{"stop":"5","next":"on"},{"trail":"10","next":"on","shares":"10","place":"20"},{"shares":"5","place":"10"},{"review":"6"},{"review":"12","stop":"10"},{"amount":"200000","left":"on"},{"half":"on"},{"parts":"calm"},{"even":"off"},{"daily":"all","next":"on"},{"idle":"6"},{"maxshare":"10"},{"locked":"day"}]
tot=collections.Counter(); n=0
for seed in range(6):
    for share,runs in ((.02,4),(.05,10)):
        p=make(seed,share,runs)
        for c in sets:
            r=st.make({**from_to,"place":"30",**c}).rules; a=ac.run(p,r,books=True); n+=1
            for w in a.waits: tot[w[0]]+=1
            assert np.isfinite(a.line).all() and (a.line>0).all()
            for (row,u,cash,line,cost) in a.books:
                if cash< -.006: tot['cash under -0.6%']+=1; got[str(c)]=min(got.get(str(c),0),round(cash,4))
            # the same share bought in two open trades at once
            by=collections.defaultdict(list)
            for t in a.trades: by[t.share].append((t.bought,t.sold if t.sold is not None else 10**9))
            for j,v in by.items():
                v.sort()
                for x,y in zip(v,v[1:]):
                    if y[0]<x[1]: twice.append(('overlap',j,x,y))
            # bought again after a stop, by the rest of the same order
            for j,v in by.items():
                for x,y in zip(v,v[1:]):
                    t=[t for t in a.trades if t.share==j and t.bought==y[0]][0]
                    q=[t for t in a.trades if t.share==j and t.bought==x[0]][0]
                    if t.asked==q.asked: tot['sold by a stop, then the rest of its own order bought it again']+=1
print('runs',n,dict(tot)); print('least cash on a day between reviews',low[0]); print('twice',twice[:5],len(twice)); print('bought more than asked',over[:3],len(over)); print('longest wait in sessions',dict(wait)); print('cash under nought in',got)
