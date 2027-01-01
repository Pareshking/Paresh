import sys,os,pickle
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500'); a=ac.run(p,settings.read('1~keepavg_50~place_40').rules,books=True)
b={str(p.dates[t])[:10]:{p.cols[j]:round(u*float(p.ff[t,j])*100,2) for j,u in B.items()} for t,B,*_ in a.books}
pickle.dump((b,[(w[0],p.cols[w[1]],str(p.dates[w[2]])[:10],str(p.dates[w[3]])[:10]) for w in a.waits]),open(S+'bt_work/decbooks.pkl','wb'))
