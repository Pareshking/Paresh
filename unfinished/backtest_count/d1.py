import sys,time,os,cProfile,pstats
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500')
ac.run(p,settings.read('1').rules)
t0=time.time()
def beat(x):
    print('beat',round(x,4),round(time.time()-t0,1),flush=True)
    if time.time()-t0>45: raise SystemExit
pr=cProfile.Profile(); pr.enable()
try: ac.run(p,settings.read(sys.argv[1]).rules,beat=beat)
except SystemExit: pass
pr.disable(); print('total',round(time.time()-t0,1)); pstats.Stats(pr).sort_stats('cumtime').print_stats(22)
