import sys,os,collections,inspect,textwrap
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
import numpy as np
from src.engine.owntest import files,settings,account as ac,results
p=files.panel('nifty_500')
src=inspect.getsource(ac._Run.orders); i='not (b.waits_for != "next" and'; assert i in src
ns=dict(ac.__dict__); exec(textwrap.dedent(src.replace(i,'not (b.waits_for == "money" and')),ns); NEW,OLD=ac._Run.orders,ns['orders']
for c in ('1','1~keepavg_50~place_40','1~shares_10','1~shares_5','1~stop_10','1~stop_5~next_on','1~trail_10~next_on','1~review_6','1~review_12','1~amount_200000','1~locked_day','1~shares_40'):
    o=[]
    for f in (OLD,NEW):
        ac._Run.orders=f; a=ac.run(p,settings.read(c).rules,books=True); w=collections.Counter(x[0] for x in a.waits); lw=max([x[3]-x[2] for x in a.waits if x[0] in('purchase','money','no money','purchase dropped')],default=0)
        again=0; by=collections.defaultdict(list)
        for t in a.trades: by[t.share].append(t)
        ex=[]
        for v in by.values():
            v.sort(key=lambda t:t.bought)
            for x,y in zip(v,v[1:]):
                if x.asked==y.asked: again+=1; ex.append((p.cols[x.share],str(p.dates[x.bought].date()),str(p.dates[x.sold].date()),x.why,str(p.dates[y.bought].date()),round(100*y.size,2)))
        o.append((round(results.a_year(a.line),2),results.fall(a.line)['pct'],w['purchase'],w['money'],w['no money'],w['purchase dropped'],int(lw),round(min(b[2] for b in a.books),4),again)); 
    print(c.ljust(26),'before',o[0],'now',o[1],ex[:3],flush=True)
