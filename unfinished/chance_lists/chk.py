import sys,os,json; C='/tmp/claude-0/s/023438141657/scratchpad/p6a'; os.chdir(C); sys.path[:0]=[C,C+'/scripts']
import pandas as pd,numpy as np,logging; logging.disable(30)
import build_rule_past as b
from types import SimpleNamespace
c=pd.read_parquet('/tmp/claude-0/s/023438141657/scratchpad/rel/nse_long_close.parquet'); c.index=pd.DatetimeIndex(c.index); g=b.grounds(c[:'2026-12-31'])
r=b.record_rule(g)
for s in r['strips']: print(s)
print('all',r['all_months'],r['all_to'],r['lists'])
run=b.by_the_records_rule(g); eq=b.weekly._curve(run); y=eq.resample('YE').last(); print('record run by year',(100*(y/y.shift().fillna(eq.iloc[0])-1)).round(1).to_dict(),'a year',100*b.bp.a_year(eq))
old=b.weekly._run(g.close,b.bp.TOTAL_MARKET,g.market,b.FIRST,{},g.cost,**b.br.TO_DECEMBER_EXIT); e2=b.weekly._curve(old); y=e2.resample('YE').last(); print('page run by year',(100*(y/y.shift().fillna(e2.iloc[0])-1)).round(1).to_dict(),'a year',100*b.bp.a_year(e2))
import inspect; k=b.run_backtest_kwargs(b.TRACK_RECORD_CONFIG); print({a:v for a,v in k.items() if a not in ('config_weights',)})
