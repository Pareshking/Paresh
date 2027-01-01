"""three.py COPY CACHE DAY: three shares for the stock page: the first of the 750's table, the last ranked one, and one listed shortly before DAY"""
import sys, pandas as pd
from pathlib import Path
C, K, DAY = Path(sys.argv[1]), Path(sys.argv[2]), pd.Timestamp(sys.argv[3])
r = pd.read_parquet(K / 'rankings.parquet'); col = next((c for c in ('Ticker', 'Symbol', 'symbol') if c in r.columns), None)
names = (r[col] if col else pd.Series(r.index)).astype(str).str.replace('.NS', '', regex=False).tolist()
rk = next(c for c in r.columns if 'rank' in c.lower()); o = pd.Series(r[rk].to_numpy(), names); o = pd.to_numeric(o, errors='coerce').dropna().sort_values()
print(o.index[0], 'strong, rank', o.iloc[0]); print(o.index[-1], 'weak, rank', o.iloc[-1])
e = pd.read_csv(C / 'data/reference/nse/equity_l.csv', dtype=str); e.columns = [c.strip() for c in e.columns]
e['d'] = pd.to_datetime(e['DATE OF LISTING'].str.strip(), format='mixed', dayfirst=True)
s = pd.read_parquet(C / 'serve/screener_prices.parquet').xs('Close', axis=1, level=-1)
n = s.notna().sum(); e = e[(e['d'] > DAY - pd.Timedelta(days=75)) & (e['d'] <= DAY - pd.Timedelta(days=12)) & e['SYMBOL'].isin(s.columns[s.loc[DAY].notna()])]
e = e[e['SYMBOL'].map(n) < 60].sort_values('d')
if len(e): x = e.iloc[-1]; print(x['SYMBOL'], 'listed', f"{x['d']:%Y-%m-%d}")
