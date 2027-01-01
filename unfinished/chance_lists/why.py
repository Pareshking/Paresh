import sys,os; C='/tmp/claude-0/s/023438141657/scratchpad/p6a'; os.chdir(C); sys.path[:0]=[C,C+'/scripts']
import pandas as pd,numpy as np,logging; logging.disable(30)
import build_rule_past as b
from src.engine import rebalance_calendar as rc, rule_past as rp, index_universe as iu, backtest_page as bp
from src.loaders import nse_indices as ni
c=pd.read_parquet('/tmp/claude-0/s/023438141657/scratchpad/rel/nse_long_close.parquet'); c.index=pd.DatetimeIndex(c.index); c=c[:'2026-12-31']
st=ni.read_compact(); m=st[st['key']==bp.TOTAL_MARKET].set_index('date')['close'].sort_index(); m.index=pd.DatetimeIndex(m.index)
h=iu.index_history(bp.TOTAL_MARKET); end=pd.Period(c.index[-1],'M')-1; px=bp.frame_for(c,iu.ever_members(h),end,to_latest=True); sec=b.weekly._industries(px.columns); before=bp.industry_history(px.columns,bp.index_file_industries()); base=b.run_backtest_kwargs(b.TRACK_RECORD_CONFIG); n=0
def go(name,**k):
    global n; n+=1
    r=b.run_backtest(f'why{n}',px,**{**base,**k},sector_map=sec,sector_before=before,_benchmark_close=m,backtest_months=(end-b.FIRST).n+1,_membership=h,stateful_history=True,history_start=b.FIRST.start_time,_actions=[]); e=b.weekly._curve(r); y=e.resample('YE').last(); hb=rp.books(r)
    print(f'{name:38s} {100*bp.a_year(e):6.2f}',(100*(y/y.shift().fillna(e.iloc[0])-1)).round(1).tolist(),'buys on',[str(d.date()) for d in list(hb)[:3]],flush=True)
go('as the record runs it'); T=rc.THROUGHOUT; old='2000-01-01'
for k,v in (('fill_rule_from',T),('members_only_scoring_from',T),('ema_warmup_from',old),('high_rule_from',old),('window_rule_from',old),('gap_returns_from',old)): go(k+' throughout',**{k:v})
go('fill and members throughout',fill_rule_from=T,members_only_scoring_from=T)
