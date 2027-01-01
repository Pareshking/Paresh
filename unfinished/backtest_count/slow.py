import sys,time,os
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500')
t0=time.time()
def beat(x):
    if time.time()-t0>40: raise SystemExit(f'after 40 s only {100*x:.0f}% done')
    
for txt in sys.argv[1:]:
    t0=time.time()
    try: a=ac.run(p,settings.read(txt).rules,beat=beat); print(txt,round(time.time()-t0,1),'s',len(a.trades),'trades',flush=True)
    except SystemExit as e: print(txt,e,flush=True)
