"""nightfiles.py DIR DAY: in a sandbox, the newer nightly files (S389) carried to DAY: made-up rows, as the night's job would have left them."""
import sys, json, shutil
from pathlib import Path
import numpy as np, pandas as pd
D, day = Path(sys.argv[1]), pd.Timestamp(sys.argv[2]); Q = Path('/tmp/claude-0/s/737984279691/scratchpad')
assert (D / '.rehearsal-sandbox').exists()
d = D / 'data'; rng = np.random.default_rng(int(day.value // 10**9) % 2**31)
for f in ('closes_beside.csv', 'highest_close.json', 'index_funds.json', 'results_days.csv', 'rule_on_past_prices.json', 'strong_by_size.csv'):
    if not (d / f).exists(): shutil.copy(Q / 'build17/data' / f, d / f)
td = [pd.Timestamp(x) for x in json.loads((d / 'nse_trading_days.json').read_text())['trading_days']]
def new(last): return [x for x in td if pd.Timestamp(last) < x <= day]
f = d / 'fear_bonds_cash.csv'; x = pd.read_csv(f); last = x.iloc[-1]; v, b, c = last.vix, last.bonds, last.cash
rows = []
for t in new(last.date):
    v = max(9, v * (1 + rng.normal(0, .05))); b *= 1 + rng.normal(0, .001); c *= 1.00015; rows.append([f'{t:%Y-%m-%d}', round(v, 2), round(b, 2), round(c, 2)])
pd.concat([x, pd.DataFrame(rows, columns=x.columns)]).to_csv(f, index=False)
f = d / 'gold.csv'; x = pd.read_csv(f); g = x.iloc[-1].close; rows = []
for t in new(x.iloc[-1].date): g *= 1 + rng.normal(0, .008); rows.append([f'{t:%Y-%m-%d}', round(g, 2)])
pd.concat([x, pd.DataFrame(rows, columns=x.columns)]).to_csv(f, index=False)
f = d / 'at_limit.csv'; x = pd.read_csv(f); end = x[x.date == x.date.max()]
more = [end.sample(frac=.8, random_state=i).assign(date=f'{t:%Y-%m-%d}') for i, t in enumerate(new(x.date.max()))]
pd.concat([x, *more]).to_csv(f, index=False)
f = d / 'price_limits.json'; t = f.read_text(); old = json.loads(t)['as_of']; f.write_text(t.replace(f'"as_of": "{old}"', f'"as_of": "{day:%Y-%m-%d}"', 1))
f = d / 'closes_beside.csv'; x = pd.read_csv(f).set_index('symbol'); add = ([pd.Timestamp('2026-12-31')] if '2026-12-31' not in x else []) + [t for t in new(max(x.columns[-1], '2026-12-31'))]
for t in add: x[f'{t:%Y-%m-%d}'] = (x.iloc[:, -1] * (1 + rng.normal(0, .018, len(x)))).round(2)
x = x.iloc[:, -8:]; x.reset_index().to_csv(f, index=False)
for n in ('highest_close.json', 'index_funds.json'):
    f = d / n; t = f.read_text(); o = json.loads(t)['to']; f.write_text(t.replace(f'"to":"{o}"', f'"to":"{day:%Y-%m-%d}"', 1))
print('night files to', day.date())
