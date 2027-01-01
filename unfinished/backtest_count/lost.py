import sys,os
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
import inspect,textwrap,collections
from src.engine.owntest import files,settings,account as ac,results
p=files.panel('nifty_500')
def go(nm,txt='1'):
    a=ac.run(p,settings.read(txt).rules); print('==',nm,round(results.a_year(a.line),4),results.fall(a.line)['pct'],collections.Counter(w[0] for w in a.waits))
    for w in a.waits:
        if w[0] not in('sale','purchase','money'): print('  ',w[0],p.cols[w[1]],'asked',p.dates[w[2]].date(),'end',p.dates[w[3]].date(),round(w[4],3),round(w[5],4))
    return a
new=go('mended')
sz=list(p.cols).index('SUZLON')
print('SUZLON now',[(p.dates[t.asked].date(),p.dates[t.bought].date(),p.dates[t.sold].date() if t.sold else None,round(t.size,4),t.waited_for,t.place) for t in new.trades if t.share==sz])
print([ (w[0],p.dates[w[2]].date(),p.dates[w[3]].date(),round(w[4],3),round(w[5],4)) for w in new.waits if w[1]==sz])
src=inspect.getsource(ac._Run.orders); i='not (b.waits_for != "next" and'; assert i in src
ns=dict(ac.__dict__); exec(textwrap.dedent(src.replace(i,'not (b.waits_for == "money" and')),ns); keep=ac._Run.orders
ac._Run.orders=ns['orders']; old=go('as before'); ac._Run.orders=keep
print('SUZLON before',[(p.dates[t.asked].date(),p.dates[t.bought].date(),p.dates[t.sold].date() if t.sold else None,round(t.size,4),t.waited_for) for t in old.trades if t.share==sz])
f=lambda a:{(w[0],p.cols[w[1]],str(p.dates[w[2]].date()),str(p.dates[w[3]].date())) for w in a.waits}
print('only new'); [print('  ',x) for x in sorted(f(new)-f(old),key=lambda x:x[2])]; print('only old'); [print('  ',x) for x in sorted(f(old)-f(new),key=lambda x:x[2])]
g=lambda a:{(p.cols[t.share],str(p.dates[t.bought].date())):round(t.size*100,2) for t in a.trades}
A,B=g(new),g(old); print('purchases only new',{k:A[k] for k in A if k not in B}); print('purchases only old',{k:B[k] for k in B if k not in A})
print('sizes off by >0.3',{k:(A[k],B[k]) for k in A if k in B and abs(A[k]-B[k])>.3})
