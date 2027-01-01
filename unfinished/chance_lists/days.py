import sys,os,pickle; C='/tmp/claude-0/s/023438141657/scratchpad/p6a'; os.chdir(C); sys.path[:0]=[C,C+'/scripts']
import pandas as pd,numpy as np,logging; logging.disable(30)
import build_rule_past as b
from src.engine import rule_past as rp, backtest_page as bp, backtest_rules as br
from src.loaders import nse_indices as ni
c=pd.read_parquet('/tmp/claude-0/s/023438141657/scratchpad/rel/nse_long_close.parquet'); c.index=pd.DatetimeIndex(c.index); c=c[:'2026-12-31']
st=ni.read_compact(); m=st[st['key']==bp.TOTAL_MARKET].set_index('date')['close'].sort_index(); m.index=pd.DatetimeIndex(m.index); out={}
for e in range(0,20):
    for rule,k in (('january',(b.weekly.LIVE_RULE,{})),('until december',({},b.br.TO_DECEMBER_EXIT))):
        r=b.weekly._run(c,bp.TOTAL_MARKET,m,b.FIRST,k[0],30.0,e,**k[1]); q=b.weekly._curve(r); q=q['2021-11-30':]; w=q[:'2025-12-31']['2021-12-31':]; yr=lambda z:100*((z.iloc[-1]/z.iloc[0])**(365.25/(z.index[-1]-z.index[0]).days)-1)
        out[rule,e]=q; print(rule,e,f'since Nov 2021 {yr(q):.1f}  2022-2025 {yr(w):.1f}  2026 {100*(q.iloc[-1]/q[:"2025-12-31"].iloc[-1]-1):.1f}  first buys {[str(d.date()) for d in list(rp.books(r))[1:3]]}',flush=True); pickle.dump(out,open('/tmp/claude-0/s/023438141657/scratchpad/f3/days.pkl','wb'))
