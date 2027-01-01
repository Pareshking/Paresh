import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work'); sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work/v2')
import mine5 as mm
from mine5 import *
B=dict(maxgap=30,part=True,lab='page',listday='first'); K=np.load(W+'K.npy')
def go(nm,rcap,buyp,lock,up=True,avg=True,**kw):
    mm.RCAP,mm.BUYP,mm.UP,mm.AVG=rcap,buyp,up,avg; r=run(**{**B,'lock':lock,**kw}); print(nm.ljust(52),*map(str,stats(r)),'since 2010',stats(r,'2009-12-31')[0],'closed',len(r['trades']),flush=True); return r
go('January (check: 27.08)',None,None,K)
t=dict(N=30,keep=135,seccap=12)
go('30, as own test says (3.3%, up to 5% at a reset)',.05,None,K,**t); go('30, as live page (5% a purchase)',.05,.05,K,**t)
go('30, own test, no waits',.05,None,None,**t); go('30, live page, no waits',.05,.05,None,**t)
t=dict(N=10,keep=45,seccap=4,capacity=.25)
go('10, as own test (10%, cap 25%)',.10,None,K,**t); go('10, own test, no waits',.10,None,None,**t)
go('10, as live page (5%, cap 15%, 8 a sector), no waits',.05,.05,None,N=10,keep=45,seccap=8)
t=dict(keep=60)
go('place 60, no average at all',.05,None,K,up=False,avg=False,**t); go('place 60, no average to sell, 50 to buy',.05,None,K,avg=False,**t)
