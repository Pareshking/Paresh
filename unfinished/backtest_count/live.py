import sys,json,time,os
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True
os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,results
t0=time.time(); p=files.panel('nifty_500'); lv=files.level('nifty_500'); print('panel',round(time.time()-t0),len(p.cols),flush=True)
for txt in sys.argv[1:]:
    t=settings.read(txt); g=results.own_run(p,t,lv)
    json.dump(g,open(S+'bt_work/live_'+txt.replace('~','_')+'.json','w'),default=str)
    print(txt,g['first'],g['last'],g['a_year'],g['after_tax'],g['fall'],g['before_2010'],g['since_2010'],g['index_a_year'],g['waits'],g['bought'],g['sold'],g['cash'],g['years_ahead'],round(time.time()-t0),flush=True)
