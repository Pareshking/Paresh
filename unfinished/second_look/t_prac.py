import sys; sys.path.insert(0,'.')
import pandas as pd
from src.newlook.figures import portfolio as p
from src.newlook.lib import systems
orig=p.young_lists
def grab(read,day,index,volume):
    eq=read["total_market"].series.equity
    e=lambda d: eq[:d].iloc[-1]
    print("dec ledger way",(e('2026-12-31')/e('2026-11-30')-1)*100,"from 1 Dec",(e('2026-12-31')/e('2026-12-01')-1)*100,"from 2 Nov",(e('2026-12-31')/e('2026-11-02')-1)*100,"from 30 Oct",(e('2026-12-31')/e('2026-10-30')-1)*100, eq.index[:2])
    pd.to_pickle(eq,'/tmp/claude-0/s/023438141657/scratchpad/audit2/eq.pkl'); sys.exit()
p.young_lists=grab
import logging; logging.disable(logging.CRITICAL)
from scripts import newlook_night as N
p.make(N._site())
