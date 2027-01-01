import pandas as pd,json
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
s=pd.read_parquet(F+'screener_prices.parquet'); sc=s.xs('Close',axis=1,level=1).ffill()
for x in ['MANAKSTEEL','SPECTRUM','AEROPLANE','GCSL','HMAAGRO','RATNAVEER','SBC','KABRAEXTRU','SHYAMMETL','SIGMAADV','BAFNAPH','NINSYS']:
    a=sc[x].dropna(); h=a.rolling(252,min_periods=1).max(); e5=a.ewm(span=50,adjust=False).mean(); e2=a.ewm(span=200,adjust=False).mean()
    print(x,[(str(d)[5:10],a[d],round((a[d]/h[d]-1)*100,1),bool(a[d]<e5[d]),bool(a[d]<e2[d])) for d in a.index[-4:]])
for k in ['shadow','shadow_breadth_long','shadow_high90','shadow_loose_exit','shadow_loose_exit_skip5','shadow_skip5']:
    t=json.load(open(D+('track_record_%s.json'%k))); print(k,{m:(v['strategy'],v['benchmark']) for m,v in t['months'].items()})
al=pd.read_csv(D+'at_limit.csv'); print(al[al.symbol.isin(['MANAKSTEEL','SIGMAADV','BAFNAPH','SHUKRAMED','KABRAEXTRU','PANACHE','NINSYS'])].to_string())
h=pd.read_parquet(D+'at_limit_history.parquet'); print(h.tail(3)); 
q=h[h.symbol.isin(['BAFNAPH','SIGMAADV','MANAKSTEEL'])] if 'symbol' in h else h; print(q.tail(30).to_string())
