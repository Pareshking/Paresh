import sys,time,os,multiprocessing as mp,resource
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.dont_write_bytecode=True; sys.path.insert(0,S+'p6a'); os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac,panel
assert 'p6a' in panel.__file__
p=files.panel('nifty_500'); base=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024
T=open(S+'bt_work/v2/'+sys.argv[1]).read().split()
def one(txt):
    t0=time.time(); last=[0]
    def beat(x):
        last[0]=x
        if time.process_time()-c0>LIM: raise SystemExit
    c0=time.process_time()
    try: a=ac.run(p,settings.read(txt).rules,beat=beat); m=f'{len(a.trades)} trades'
    except SystemExit: m=f'STOPPED at {100*last[0]:.0f}%'
    except Exception as e: m=f'ERROR {type(e).__name__} {str(e)[:100]}'
    print(f'{txt:60s} cpu {time.process_time()-c0:6.1f} wall {time.time()-t0:6.1f} peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024} MB  {m}',flush=True)
LIM=float(sys.argv[2]); print('panel peak',base,flush=True)
for t in T:
    q=mp.get_context('fork').Process(target=one,args=(t,)); q.start(); q.join()
print('ALL DONE')
