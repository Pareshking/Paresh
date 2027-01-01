# the live page's engine (run_backtest with the page's own keywords) on the own test's panel since July 1999, no waiting; beside the own test with waiting off
import sys,os,json,pickle,time
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+'p6b'); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
import pandas as pd,numpy as np
from src.engine.owntest import files,settings,account as ac,results
from src.engine import backtester as bt, early_history as eh, backtest_page as bp, rebalance_calendar as rc
from src.core.config import DEFAULT_STOCK_CAP,DEFAULT_SECTOR_CAP
from dataclasses import replace
p=files.panel('nifty_500'); lv=files.level('nifty_500')
gate=pd.DataFrame(p.gate,index=p.dates,columns=p.cols); now=p.sectors
before=bp.industry_history(list(p.cols),bp.index_file_industries(),bp.industry_map(list(p.cols),bp.index_file_industries())[0])
fn=bt.run_backtest
while hasattr(fn,'__wrapped__'): fn=fn.__wrapped__
def live(n,keep,cap=DEFAULT_STOCK_CAP,**kw):
    k=dict(top_n=n,rebal_freq=21,config_weights=settings.LIVE_WEIGHTS,cost_bps=30.0,buffer_n=keep,ema_period=50,exit_ema_period=200,high_pct=.8,fill_rule_from=rc.THROUGHOUT,members_only_scoring_from=rc.THROUGHOUT,hold_cap=.15,hold_cap_from=None,buy_size=.05,weight_reset_months=(3,9),stock_cap=cap,sector_cap=DEFAULT_SECTOR_CAP)
    k.update(kw)
    g=fn('x',p.frame,_benchmark_close=lv,sector_map=p.sectors,sector_before=before,_membership=p.membership,backtest_months=330,stateful_history=True,history_start=pd.Timestamp('1999-07-01'),_actions=[],_buy_gate=gate,cost_from=eh.cost_schedule(30.0),**k)
    return g
def say(nm,line):
    line=line.loc[:'2026-12-31']; f=results.fall(line); print(nm.ljust(46),line.index[0].date(),line.index[-1].date(),round(results.a_year(line),3),f['pct'],'since 2010',round(results.a_year(line.loc['2009-12-31':]),3),flush=True)
if __name__=='__main__':
    for nm,n,keep in (('20 shares',20,90),('30 shares',30,135),('10 shares',10,45)):
        g=live(n,keep); line=pd.Series(g['equity_curve']).dropna(); pickle.dump(g,open(S+f'bt_work/v2/live_{n}.pkl','wb')); say('live page '+nm,line); e=str(line.index[-1].date())
        r=settings.read(f'1~locked_any~shares_{n}~place_{keep}').rules
        def one(nm,r):
            a=ac.run(p,r,books=True); say(nm,a.line.loc[:e]); z=np.array([x['cash'] for x in a.reviews]); print('     cash after a review, mean %',round(100*z.mean(),2),' shares held, mean',round(np.mean([x['held'] for x in a.reviews]),1),' over 5% when bought',sum(t.size>.0501 for t in a.trades),' over an equal part by 0.1',sum(t.size>1/n+.001 for t in a.trades),'of',len(a.trades))
        one('own test, no waiting',r)
        if n==30: one('own test with 5% a purchase between',replace(r,buys=.05))
        if n==10:
            one('own test with at most 5% when bought',replace(r,max_share=.05,grow=.15))
            x=settings.read(f'1~locked_any~shares_10~place_45~maxshare_5').rules; one('own test, form maxshare_5',x)
            g=live(10,45,cap=.10); say('live page 10 shares, max in one stock 10%',pd.Series(g['equity_curve']).dropna())
