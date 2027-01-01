"""count2.py DAY: a count of its own, from the exchange's raw rows and index files of tonight; nothing of the cut is read but the list of the 750 (names) """
import json, sys, pandas as pd, numpy as np
S = '/tmp/claude-0/s/023438141657/scratchpad/'; DAY = pd.Timestamp(sys.argv[1]); F = S + 'audit2/files/'; D = S + 'audit2/site/data/'; C = f'{S}past/{sys.argv[1]}/'
lc = pd.read_parquet(F + 'nse_long_close.parquet').astype(float); lc.index = pd.DatetimeIndex(lc.index); full = lc; lc = lc.loc[:DAY]
# the members, walked by hand through the changes
h = json.load(open(D + 'membership_history.json')); al = {k: v['new_symbol'] for k, v in h['aliases'].items()}
def members(t):
    m = set(t['baseline']['symbols'])
    for c in t['changes']:
        if c['date'] <= sys.argv[1]: m = (m - set(c['removed'])) | set(c['added'])
    return {al.get(s, s) for s in m}
res = {'day': sys.argv[1]}
print('sessions: last', lc.index[-1].date(), 'before', lc.index[-2].date())
for name, t in (('750', h['indices']['nifty_total_market']), ('500', h['indices']['nifty_500']), ('50', h['indices']['nifty_50'])):
    m = sorted(members(t)); x = lc[[s for s in m if s in lc.columns]]; r = x.iloc[-1] / x.iloc[-2] - 1
    print(f'\n{name}: {len(m)} members, {r.notna().sum()} with both closes; rose {(r > 0).sum()}, fell {(r < 0).sum()}, same {(r == 0).sum()}; median {r.median() * 100:.2f}%')
    y = x.iloc[-252:]; yr = x.loc[DAY - pd.DateOffset(years=1):]
    print(f'  new one-year high: {(x.iloc[-1] >= yr.max()).sum()} (a calendar year), {(x.iloc[-1] >= y.max()).sum()} (252 sessions); low: {(x.iloc[-1] <= yr.min()).sum()}, {(x.iloc[-1] <= y.min()).sum()}')
    for n in (50, 200):
        e, w = x.ewm(span=n, adjust=False).mean().iloc[-1], x.rolling(n).mean().iloc[-1]
        ok = x.notna().sum() >= n; a = x.iloc[-1]
        print(f'  above the {n}-day average: simple {(a > w)[w.notna()].sum()} of {w.notna().sum()} = {(a > w)[w.notna()].mean() * 100:.1f}%; exponential {(a > e)[ok].sum()} of {ok.sum()} = {(a > e)[ok].mean() * 100:.1f}%')
    if name == '750':
        print('  rises:', ', '.join(f'{k} {v * 100:+.2f}' for k, v in r.nlargest(8).items())); print('  falls:', ', '.join(f'{k} {v * 100:+.2f}' for k, v in r.nsmallest(8).items()))
        k = pd.cut(r * 100, [-101, -10, -5, -2, 0, 2, 5, 10, 1000]).value_counts().sort_index(); print('  by size:', {str(a): int(b) for a, b in k.items()})
i = pd.read_parquet(D + 'nse_indices_history.parquet'); j = pd.read_csv(D + 'nse_indices_recent.csv'); i['date'] = pd.to_datetime(i['date']); j['date'] = pd.to_datetime(j['date']); i = pd.concat([i, j[i.columns]]); v = pd.read_csv(D + 'fear_bonds_cash.csv', parse_dates=['date']); i = pd.concat([i, pd.DataFrame({'date': v['date'], 'key': 'india_vix', 'close': v['vix']})])
i = i[i['date'] <= DAY].sort_values('date'); print()
for n in ('Nifty 50', 'Nifty 500', 'Nifty Total Market', 'Nifty Next 50', 'Nifty Midcap 150', 'Nifty Smallcap 250', 'Nifty Microcap 250', 'Nifty Bank', 'India VIX'):
    x = i[i['key'] == n.lower().replace(' ', '_')].set_index('date')['close']
    if len(x) > 1: z = x.pct_change(fill_method=None); w = z[z.index < DAY]; b = w[w <= z.iloc[-1]] if z.iloc[-1] < 0 else w[w >= z.iloc[-1]]; print(f'  {n}: {x.iloc[-1]:.2f}, before {x.iloc[-2]:.2f} ({x.index[-2].date()}), {z.iloc[-1] * 100:+.2f}%; as large last {b.index[-1].date() if len(b) else "never"} since {x.index[0].date()}')
# turnover of the 750 and the whole exchange, from the raw rows
import pyarrow.parquet as pq
p = pq.read_table(F + 'nse_raw_pack.parquet', columns=['date', 'series', 'symbol', 'close', 'prev_close', 'volume', 'value'], filters=[('date', '==', DAY)]).to_pandas(); p = p[p.series.isin(['EQ', 'BE', 'BZ'])]
q = p.close / p.prev_close - 1; print(f'\nwhole exchange (EQ, BE, BZ): {len(p)} rows, rose {(q > 0).sum()}, fell {(q < 0).sum()}, same {(q == 0).sum()}; value {p.value.sum() / 1e7:.0f} crore')
print('counted')
