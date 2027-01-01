"""How many companies told their first result after the usual last day (45 or 60 days) though within 21 days of their first trading day."""
import pandas as pd
import glob, os
S = '/tmp/claude-0/s/023438141657/scratchpad'
import glob, os
c = S + '/audit2/files/nse_long_close.parquet'
L = pd.read_parquet(c); L.index = pd.DatetimeIndex(L.index); first = L.apply(lambda x: x.first_valid_index())
t = pd.read_csv(S + '/audit2/site/data/results_told.csv', dtype=str).iloc[:, :3]; t.columns = ['s', 'q', 'told']; t['told'] = pd.to_datetime(t['told']); t['first'] = pd.to_datetime(t['s'].map(first))
t = t[t['first'] > '2023-06-15']; t['end'] = pd.to_datetime(t['q']) + pd.offsets.MonthEnd(0)
t['due'] = t['end'] + pd.to_timedelta([60 if e.month == 3 else 45 for e in t['end']], unit='D')
t = t[t['told'] >= t['first']].sort_values('told').groupby('s').head(1)
late = t[t['told'].dt.normalize() > t['due']]
w = late[(late['told'].dt.normalize() <= late['first'] + pd.Timedelta(days=21)) & (late['due'] >= late['first'])]
print(len(t), 'first results after the listing;', len(late), 'after the usual last day;', len(w), 'of them within 21 days of the first trading day, the usual day being on or after it')
print(w.sort_values('first').tail(14)[['s', 'q', 'first', 'due', 'told']].to_string())
print('to', L.index[-1])
