from base import *
n=pd.read_csv(D+'nsdl_fpi_daily.csv',parse_dates=['date']).sort_values('date').reset_index(drop=True)
full=pd.DatetimeIndex(sorted(set(idx().date)))
n['tday']=[full[full<d][-1] for d in n.date]
print(n[n.date>='2026-10-28'][['date','tday','equity_net','source']].to_string())
n['r21']=n.equity_net.rolling(21).sum()
print(n[n.date.isin(pd.to_datetime(['2026-10-01','2026-10-05','2026-09-30','2026-12-01','2026-12-02','2026-12-03','2026-01-01','2026-01-02','2025-12-31','2025-12-01','2025-12-02','2026-01-05']))][['date','tday','r21']])
dup=n[n.tday.duplicated(keep=False)]; print('two report rows for one trading day',len(dup)); print(dup[['date','tday','equity_net']].tail(14).to_string())
g=n.groupby('tday').equity_net.sum(); r=g.rolling(21).sum()
for d in ['2027-01-01','2026-12-31','2026-12-01','2026-11-30','2026-01-01','2025-12-31','2026-10-01']: print(d, round(r.loc[:d].iloc[-1]), r.loc[:d].index[-1].date())
