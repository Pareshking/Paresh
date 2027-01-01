# the mended panel (p6a) beside the old (p6b): same trades? argv1 = copy
import sys,os,hashlib,time
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.dont_write_bytecode=True; sys.path.insert(0,S+sys.argv[1]); os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500')
for t in ['1~stop_5~next_on~from_310','1~trail_10~next_on~from_310~buyavg_100','1~daily_all~next_on~from_290~cross_on','1','1~stop_10']:
    a=ac.run(p,settings.read(t).rules); print(t,len(a.trades),hashlib.md5(repr(a.trades).encode()).hexdigest()[:12],flush=True)
