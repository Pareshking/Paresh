import logging; logging.disable(50)
import pandas as pd
from src.newlook.lib import changes
T,raw=changes.table(pd.Timestamp('2027-01-01'))
print(T.status.value_counts())
for s in ['BNAGROCHEM','SADHNANIQ','VEDL','GUJENERGY','CUB','KAPSTON','PASHUPATI','RMDRIP','BOSCHLTD','HINDWAREAP','TVSHLTD']: print(T[T.code==s].head(4).to_string(header=False))
Y=T[(T.date>'2026-01-01')&(T.status!='ok')&(T.kind!='dividend')]; print(Y.to_string())
for r in changes.rows_of(pd.Timestamp('2027-01-01')):
    if r['symbol'] in('BNAGROCHEM','SADHNANIQ','BOSCHLTD'): print(r)
