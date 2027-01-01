import pandas as pd,json,numpy as np
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
fp=pd.read_csv(D+'nsdl_fpi_daily.csv',parse_dates=['date']).set_index('date').sort_index()
x=fp.loc['2026-11-28':'2027-01-05',['equity_net','primary_net']]; print(x.head(4),x.tail(2))
t=fp.index; prev=pd.Series(t[:-1],index=t[1:]); g=fp.iloc[1:].copy(); g['tr']=prev.values; m=g.groupby(g.tr.dt.to_period('M')).equity_net.sum(); print(m.tail(12).round(0).to_dict(), 'dec prim',g[g.tr.dt.to_period('M')=='2026-12'].primary_net.sum(),'jan-nov',m['2026-01':'2026-11'].sum(), m.nlargest(3))
mh=json.load(open(D+'membership_history.json')); print(type(mh),list(mh)[:10]); 
for k in list(mh)[:10]: print(k,str(mh[k])[:300])
