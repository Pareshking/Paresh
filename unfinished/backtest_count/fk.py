import sys,os
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500'); a=ac.run(p,settings.read('1').rules,books=True); c=list(p.cols)
j=c.index('FKONCO'); print('trades of FKONCO',[t for t in a.trades if t.share==j]); print([(str(p.dates[r['at']].date()),j in r['bought'],r['cash']) for r in a.reviews if j in r['bought'] or j in r['asked']])
seen={t.share for t in a.trades}; 
n=0; ex=[]
for r in a.reviews:
    for b in r['bought']:
        ok=any(t.share==b and t.asked==r['at'] for t in a.trades)
        if not ok: n+=1; ex.append((c[b],str(p.dates[r['fill']].date()),round(r['cash'],4)))
print('in the book of a review, never bought at it',n,ex)
print('waits for these',[(w[0],c[w[1]],str(p.dates[w[2]].date())) for w in a.waits if w[0]=='no money'])
# books: shares counted at month end v shares chosen
