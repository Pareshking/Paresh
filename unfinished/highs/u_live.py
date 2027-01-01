"""Does the all-time high move a rank or the qualified list? The live engine on the 750, with today's list, the new highs, and nonsense (x10)."""
import sys,os; S='/tmp/claude-0/s/023438141657/scratchpad'; C=f'{S}/p6a'; sys.path.insert(0,C); os.chdir(C)
import pandas as pd, numpy as np
from src.engine import pipeline as p
from src.engine.exit_watch import qualified_ranks
from src.loaders import ath_loader
T=pd.read_pickle(f'{S}/f2_work/o_table.pkl'); R=pd.read_parquet(f'{S}/rel/rankings.parquet'); st=pd.read_parquet(f'{S}/rel/screener_prices.parquet')
st.index=pd.DatetimeIndex(st.index); c=st.xs('Close',axis=1,level=1).apply(pd.to_numeric,errors='coerce')['2024-12-01':]; v=st.xs('Volume',axis=1,level=1).apply(pd.to_numeric,errors='coerce')['2024-12-01':]
m=[s for s in R.Symbol if s in c]; c,v=c[m],v[m]; info=R[['Symbol','Company Name','Industry','Indices']]; caps=R.set_index('Symbol')['Market Cap (Cr)']*1e7
real=ath_loader.ath_series; out={}
for k,f in (('today',real),('new',lambda path=None:T['new_high']),('x10',lambda path=None:real()*10),('none',lambda path=None:pd.Series(dtype=float))):
    ath_loader.ath_series=f
    calc=p.build_engine(c,c,c,c,v,info,caps); _,d=p.rank_with_weights(calc,[.1,.3,.3,.2,.1],info,caps,c); d=d.set_index('Symbol',drop=False); out[k]=(d['Rank'],d['Score'],qualified_ranks(d),d['% ATH'])
b=out['today']
for k in ('new','x10','none'): o=out[k]; print(k,'rank same',o[0].equals(b[0]),'score same',o[1].equals(b[1]),'qualified list same',o[2].equals(b[2]),len(b[2]),'% ATH changed for',int(((o[3]-b[3]).abs()>.01).sum()))
