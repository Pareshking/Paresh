import sys,os
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
import numpy as np
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500')
for n in (30,40):
    a=ac.run(p,settings.read(f'1~shares_{n}').rules,books=True); rs={x['fill']:x for x in a.reviews}; e=100/n
    A=[(p.cols[t.share],str(p.dates[t.bought].date()),round(100*t.size,2),rs.get(t.bought,{}).get('reset'),rs.get(t.bought,{}).get('held')) for t in a.trades]
    big=[x for x in A if x[2]>e+.1]; print(n,'over equal part',len(big),'of which at a return to equal parts',sum(x[3] is True for x in big),'max',max(A,key=lambda x:x[2]))
    oth=[x for x in big if x[3] is not True]; print('  not at a reset:',len(oth),sorted(oth,key=lambda x:-x[2])[:6])
    few=[(str(p.dates[x['fill']].date()),x['held']) for x in a.reviews if x['held']<n and not x['reset'] and x['bought']]; print('  other reviews with fewer shares and a purchase:',len(few),few[:5])
    f2=[x for x in A if x[3] is False and x[4] and x[4]<n]; print('  purchases there: max size',max([x[2] for x in f2],default=None),'median',np.median([x[2] for x in f2]),len(f2))
    al=[w for (t,u,c,l,k) in a.books for w in [(len(u),rs[t]['reset'])] if t in rs and rs[t]['reset']]; print('  returns to equal parts with fewer than n held',sum(x[0]<n for x in al),'of',len(al))
    # most at a reset
    m=[(max(v*p.ff[t,j] for j,v in u.items()),str(p.dates[t].date()),len(u)) for (t,u,c,l,k) in a.books if t in rs and rs[t]['reset']]; print('  most in one share right after a return to equal parts',sorted(m)[-3:],'over equal part',sum(x[0]>1/n+.001 for x in m))
