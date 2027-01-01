from base import *
n=pd.read_csv(D+'nsdl_fpi_daily.csv',parse_dates=['date']); print(n.tail(4).to_string()); print(n.source.value_counts()); print(n.date.diff().dt.days.value_counts().head())
n=n.sort_values('date').reset_index(drop=True)
td=json.load(open(D+'nse_trading_days.json')); print(str(td)[:300])
# trade day = previous row's date approx: previous trading day
t=px().index; 
import bisect
full=pd.DatetimeIndex(sorted(set(idx().date)|set(t)))
n['tday']=[full[full<d][-1] if (full<d).any() else pd.NaT for d in n.date]
m=n.groupby(n.tday.dt.to_period('M'))[['exchange_net','primary_net','equity_net']].sum(); print(m.tail(6).round(0))
mr=n.groupby(n.date.dt.to_period('M'))[['exchange_net','primary_net','equity_net']].sum(); print('by report',mr.tail(3).round(0))
s=lambda a,b:(m.loc[a:b].sum()/1e5).round(3).to_dict()
print('12m to nov',s('2025-12','2026-11')); print('since rec',s('2024-10','2026-11')); print('since 2021',s('2021-01','2026-11')); print('2016 on',s('2016-01','2026-12'))
print('21 days', n.equity_net.iloc[-21:].sum(), n.tday.iloc[-21:].iloc[[0,-1]].tolist())
r21=n.equity_net.rolling(21).sum(); print('pct', (r21.dropna()<r21.iloc[-1]).mean())
for d in ['2026-12-01','2026-01-01','2026-10-01']:
    q=n[n.tday<=d]; print(d,q.equity_net.iloc[-21:].sum(), q.tday.iloc[-1]); q=n[n.date<=d]; print('  by report',q.equity_net.iloc[-21:].sum())
print('biggest months', (m.equity_net/1e5).sort_values().tail(4))
d=pd.read_csv(D+'nse_dii.csv'); print(d.kind.value_counts()); dm=d[d.kind=='month'].set_index('period').net; print(dm.tail(4)); 
print('dii 12m',dm.loc['2025-12':'2026-11'].sum()/1e5,'rec',dm.loc['2024-10':'2026-11'].sum()/1e5,'2021',dm.loc['2021-01':'2026-11'].sum()/1e5, 'neg', dm[dm<0].tail(3).to_dict(), dm.index[0])
dd=d[(d.kind=='day')]; x=dd[dd.period.str.startswith('2026-12')]; print('dec dii',x.net.sum(),x.period.iloc[[0,-1]].tolist(),len(x)); print(dd.period.iloc[[0,-1]].tolist())
both=pd.DataFrame({'f':m.equity_net.values},index=m.index.astype(str)).join(dm); b=both.loc['2025-12':'2026-11']; print(b,(np.sign(b.f)!=np.sign(b.net)).sum())
f=pd.read_csv(D+'fii_dii_flows.csv'); print(f.tail(6).to_string())
