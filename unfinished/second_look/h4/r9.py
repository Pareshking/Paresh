import logging; logging.disable(50)
import pandas as pd
from src.newlook.lib import changes
from src.loaders import nse_prices
h=nse_prices.load(); a=h['actions']; a=a[a.kind!='dividend']
T,raw=changes.table(pd.Timestamp('2027-01-01'))
g=a.groupby(['symbol','ex_date']).filter(lambda x:x.kind.nunique()>1); print(g[g.ex_date>='2024-10-01'].to_string())
for r in changes.rows_of(pd.Timestamp('2027-01-01')):
    if len(r.get('kinds',[]))>1 or r['symbol']=='BOSCHLTD': print(r)
c=T[(T.status=='ok')&T.kind.isin(['split','bonus','consolidation'])]
print(len(c)); c=c.assign(w=[changes.words(r.kind,r.factor,r.code,r.date) for r in c.itertuples()], m=[1/r.factor for r in c.itertuples()]); print(c.w.value_counts().to_string()); print(c[(c.w=='')|c.w.str.contains(r'1 became \d+\.')|~c.w.str.startswith('1 ')][['code','date','kind','factor','w','m']].to_string())
