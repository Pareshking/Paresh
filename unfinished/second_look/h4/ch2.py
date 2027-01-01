import logging; logging.disable(50)
import pandas as pd
from src.newlook.lib import changes
from src.loaders import nse_prices
day=pd.Timestamp('2027-01-01')
T,raw=changes.table(day); h=nse_prices.load(); a=h['actions']; print(a.columns.tolist(),len(a),a.ex_date.min(),a.ex_date.max()); print(raw.index[0],raw.index[-1],raw.shape)
for s in ['BNAGROCHEM','SADHNANIQ','HINDWAREAP','TVSHLTD','EFCIL']: print(s, s in raw.columns, a[(a.symbol==s)].sort_values('ex_date').tail(4)[['ex_date','kind','price_factor','subject' if 'subject' in a else 'kind']].values.tolist())
b=a[(a.kind!='dividend')&(a.ex_date>'2026-01-01')&(a.ex_date<=day)&~a.symbol.isin(raw.columns)]
print(len(b), b.symbol.nunique(), b.kind.value_counts().to_dict())
have=set(T.code); print([ (r.symbol,str(r.ex_date)[:10],r.kind,r.price_factor) for r in b.itertuples()][:80])
c=a[(a.kind!='dividend')&(a.ex_date>'2026-01-01')&(a.ex_date<=day)&a.symbol.isin(raw.columns)]
m=[(r.symbol,str(r.ex_date)[:10],r.kind,r.price_factor) for r in c.itertuples() if not ((T.code==r.symbol)&((T.date-r.ex_date).abs()<=pd.Timedelta(days=6))).any()]
print('in the closes but not told',len(m),m[:40])
