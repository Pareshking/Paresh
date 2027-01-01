# what the dropped purchase is worth, and a hole in the first weeks: the page's engine with one line changed in memory only
import sys,os
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
import inspect,textwrap
from src.engine.owntest import files,settings,account as ac,results
p=files.panel('nifty_500')
def go(nm,txt='1'):
    a=ac.run(p,settings.read(txt).rules); f=results.fall(a.line); print(nm.ljust(40),round(results.a_year(a.line),3),round(results.a_year(a.taxed),3),f['pct'],f['low'],results.waits(a),flush=True)
go('as it is'); go('December as it is','1~keepavg_50~place_40')
src=inspect.getsource(ac._Run.orders); old='not (b.waits_for == "money" and self.sells and self.cash < .98 * b.part)'; assert old in src
ns=dict(ac.__dict__); exec(textwrap.dedent(src.replace(old,'not (self.sells and self.cash < .98 * b.part)')),ns); keep=ac._Run.orders
ac._Run.orders=ns['orders']; go('a limit purchase also waits for its money'); go('December, the same','1~keepavg_50~place_40'); ac._Run.orders=keep
