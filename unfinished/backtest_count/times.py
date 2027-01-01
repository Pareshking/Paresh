import sys,time,os
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500')
T=['1','1~daily_all','1~daily_avg','1~daily_avg~next_on~from_306','1~trail_v2.5','1~review_d1~from_306','1~review_d1','1~filter_half~favg_200','1~rough_20','1~ever_10','1~base_10','1~mintrade_1','1~value_1000-50000','1~thin_on','1~parts_calm','1~shares_200~place_500','1~day_c15','1~sectors_3','1~traded_20','1~wild_20','1~stop_10~daily_all~trail_10~review_d5']
for txt in T:
    t0=time.time()
    def beat(x):
        if time.time()-t0>45: raise SystemExit(f'after 45 s only {100*x:.0f}% done')
    try: a=ac.run(p,settings.read(txt).rules,beat=beat); print(txt,round(time.time()-t0,1),'s',len(a.trades),'trades',flush=True)
    except SystemExit as e: print(txt,e,flush=True)
    except Exception as e: print(txt,'ERROR',type(e).__name__,str(e)[:120],flush=True)
