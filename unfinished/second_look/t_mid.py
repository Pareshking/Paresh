import sys; sys.path.insert(0,'.')
import logging; logging.disable(logging.CRITICAL)
import pandas as pd
from scripts import newlook_night as N
from src.newlook.figures import sectors as se, portfolio as pf, dashboard
from src.newlook.lib import sector_counts, share_past, systems, past_prices, book_figures as bf
from src.engine.index_universe import index_history, ever_members
from src.engine.membership import members_on
from src.loaders import former_members
from src.loaders.nse_classification import fetch_sector_map
site=N._site(); read=systems.all_of(site); tm=read['total_market']; day=tm.as_of
h=index_history('nifty_total_market') if True else None
own=former_members.with_former_members(tm.deep,h)
px,_=past_prices.daily(own,ever_members(h),"2008-01-01")
d=pd.Timestamp('2026-07-01'); m=members_on(h,d,canonical=True)
sec=fetch_sector_map(); hc=[s for s in m if sec.get(s)=='Healthcare']
a=share_past.moved(px,m,d,day)
prices=former_members.with_former_members(dashboard._wide({k:y for k,y in read.items() if y is not None}),h)
b=bf.average_share(prices,m,d,day)
for n,x in (('sectors',a),('portfolio',b)):
    q=x[[s for s in hc if s in x.index]]; print(n,len(x),round(x.median(),3),'hc',len(q),round(q.median(),3))
print('only sectors',sorted(set(a.index)-set(b.index)),'only portfolio',sorted(set(b.index)-set(a.index)), 'hc members',len(hc), 'no sector', [s for s in m if s not in sec][:10])
c=pd.concat([a,b],axis=1).dropna(); print(c[(c[0]-c[1]).abs()>.05].round(2).to_string())
