import pandas as pd
F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
s=pd.read_parquet(F+'screener_prices.parquet'); sc=s.xs('Close',axis=1,level=1)
l=pd.read_csv('get-lists.csv'); l.columns=['d','kind','sym','act','price','w','why']
l['close']=[sc[x].get(pd.Timestamp(d)) if x in sc.columns else None for x,d in zip(l.sym,l.d)]
l['diff']=(l.price/l.close-1)*100
print(l.groupby('d')['diff'].agg(lambda x:(x.abs()>.05).sum()), l.groupby('d').size().tail(3)); print(l[l.d=='2026-12-31'].to_string()); print(l[(l['diff'].abs()>.05)&(l.d<'2026-12-31')].to_string())
t=pd.read_csv('get-trades.csv'); t.columns=['co','sym','b','s','pb','ps','ch','days','why','kind']
t['cb']=[sc[x].get(pd.Timestamp(d)) if x in sc.columns else None for x,d in zip(t.sym,t.b)]; t['cs']=[sc[x].get(pd.Timestamp(d)) if x in sc.columns and isinstance(d,str) else None for x,d in zip(t.sym,t.s)]
print(t[((t.pb/t.cb-1).abs()>.001)|((t.ps/t.cs-1).abs()>.001)].to_string())
