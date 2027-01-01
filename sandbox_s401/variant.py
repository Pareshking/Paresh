"""variant.py DIR SHIFT DAY: in a copy of a sandbox every third nightly file is taken away, every third ends two sessions early, every third is empty."""
import json, sys
from pathlib import Path
import pandas as pd
D, shift, day = Path(sys.argv[1]), int(sys.argv[2]), pd.Timestamp(sys.argv[3]); d = D / 'data'; assert (D / '.rehearsal-sandbox').exists()
ONLY = sys.argv[4:]
F = ['at_limit.csv', 'benchmark_indices.csv', 'breadth_history.csv', 'closes_beside.csv', 'fear_bonds_cash.csv', 'gold.csv', 'highest_close.json', 'index_funds.json', 'nsdl_fpi_daily.csv',
     'results_calendar.csv', 'rule_on_past_prices.json', 'strong_by_size.csv', 'qualified_now.json', 'nse_dii.csv', 'results_days.csv', 'price_limits.json', 'momentum_health_750.csv', 'record_books.json',
     'momentum_health.csv', 'results_told.csv', 'book_exposure.csv', 'nse_market_caps.csv', 'fii_dii_flows.csv', 'results_calendar_meta.json']
td = [pd.Timestamp(x) for x in json.loads((d / 'nse_trading_days.json').read_text())['trading_days'] if pd.Timestamp(x) <= day]; upto = td[-3]; iso = f'{upto:%Y-%m-%d}'
for i, n in enumerate(F):
    if ONLY and n not in ONLY: continue
    f, how = d / n, ('missing', 'old', 'empty')[(i + shift) % 3]
    if not f.exists(): print(n, 'was not there'); continue
    if how == 'missing': f.unlink()
    elif how == 'empty':
        if n.endswith('.csv'): f.write_text(f.read_text().splitlines()[0] + '\n')      # the heading alone
        else: f.write_text('{}')
    elif n.endswith('.json'):
        x = json.loads(f.read_text())
        for k in ('to', 'as_of', 'fetched_on', 'prices_to', 'day', 'date'):
            if isinstance(x, dict) and isinstance(x.get(k), str) and x[k][:4] == str(day.year): x[k] = iso
        f.write_text(json.dumps(x))
    else:
        x = pd.read_csv(f, dtype=str)
        if n == 'closes_beside.csv': x = x[[c for c in x.columns if c[:2] != '20' or c <= iso]]
        else:
            c = next((c for c in x.columns if c.lower() in ('date', 'day', 'as_of', 'month', 'told', 'when')), None)
            if c and n != 'results_calendar.csv': x = x[x[c].astype(str).str[:10] <= iso]
        x.to_csv(f, index=False)
    print(n, how)
