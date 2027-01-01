import sys; sys.path.insert(0,'.')
import logging; logging.disable(logging.CRITICAL)
import pandas as pd
from scripts import newlook_night as N
from src.newlook.lib import share_past as sp, systems, past_prices
from src.engine.index_universe import index_history, ever_members
from src.loaders import former_members
site=N._site(); tm=systems.all_of(site)['total_market']
h=index_history('nifty_total_market'); own=former_members.with_former_members(tm.deep,h)
new,_=past_prices.daily(own,ever_members(h),"2008-01-01"); old,_=past_prices.daily(own,ever_members(h),"2008-01-01",filed=True)
who=list(tm.data.index) if hasattr(tm,'data') else list(own.columns)
for back in (0,20,21,22,23,62,63,64):
    d=new.index[-1-back]; a=sp.above_average(new)[1].loc[d]; b=sp.above_average(old)[1].loc[d]
    cols=a.index.intersection(b.index); dif=[c for c in cols if bool(a[c])!=bool(b[c])]
    print(d.date(),[(c,bool(b[c]),bool(a[c]),int(old[c].loc[:d].notna().sum()),int(new[c].loc[:d].notna().sum())) for c in dif][:8])
