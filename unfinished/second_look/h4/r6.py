import logging; logging.disable(50)
import pandas as pd
from src.newlook.figures import stock
import inspect
print([l for l in inspect.getsource(stock).splitlines() if l.startswith('def ground') or l.startswith('class Ground')])
from src.newlook.lib import changes
T,raw=changes.table(pd.Timestamp('2027-01-01'))
print(raw.shape, raw.index[0], raw.index[-1])
import json
from src.loaders import nse_prices
h=nse_prices.load(); print(h['closes'].shape, h['actions'].shape, h['actions'].symbol.nunique()); print({k:(v if len(str(v))<300 else str(v)[:300]) for k,v in h['notes'].items()})
raw.iloc[[-1]].T.to_csv('/tmp/claude-0/s/023438141657/scratchpad/audit2/h4/raw_last.csv')
for s in ['BNAGROCHEM','SADHNANIQ']: print(s, s in raw.columns, s in h['closes'].columns, h['actions'][h['actions'].symbol==s].to_string())
