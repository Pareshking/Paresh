import pandas as pd,json,numpy as np
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
exec(open('s7.py').read().split('for k,h')[0])
al=set(sum(H.values(),[]))
r=pd.read_csv(D+'results_calendar.csv'); r=r[(r.date>='2027-01-02')]; print(len(r), r.date.max()); print(r[r.symbol.isin(al|{'ETERNAL','FORCEMOT','UNITEDPOLY'})].to_string()[:3000])
a=pd.read_parquet(F+'nse_actions_pack.parquet'); a['ex_date']=pd.to_datetime(a.ex_date); x=a[(a.ex_date>='2027-01-01')&a.symbol.isin(al)]; print(x[['symbol','ex_date','purpose']].to_string()); print(a[a.ex_date>='2027-01-01'].ex_date.max())
p=json.load(open(D+'price_limits.json')); print({k:(str(v)[:200]) for k,v in p.items()})
