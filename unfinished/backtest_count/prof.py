import sys,time,os,cProfile,pstats
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500')
for t in ('1~from_306~stop_10','1~from_306~stop_10~next_on'):
    t0=time.time(); c=time.process_time(); pr=cProfile.Profile(); n=[0]; O=ac._Run.next_shares
    def cnt(self,*a): n[0]+=1; return O(self,*a)
    ac._Run.next_shares=cnt; pr.enable(); a=ac.run(p,settings.read(t).rules); pr.disable(); ac._Run.next_shares=O
    print(t,'seconds',round(time.time()-t0,1),'cpu',round(time.process_time()-c,1),'evenings with a next share',n[0],'trades',len(a.trades),flush=True)
pstats.Stats(pr).sort_stats('cumulative').print_stats(16)
