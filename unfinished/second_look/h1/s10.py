import pandas as pd,json,numpy as np
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
mh=json.load(open(D+'membership_history.json')); q=mh['indices']['nifty_total_market']; 
def mem(d):
    s=set(q['baseline']['symbols'])
    for c in q['changes']:
        if c['date']<=d: s|=set(c.get('added',[])); s-=set(c.get('removed',[]))
    return s
al={k:v['new_symbol'] for k,v in mh['aliases'].items()}
s=pd.read_parquet(F+'screener_prices.parquet'); sc=s.xs('Close',axis=1,level=1).ffill(); c=pd.read_parquet(F+'nse_long_close.parquet').ffill()
for d in ['2026-01-01','2025-12-31']:
    M=[al.get(x,x) for x in mem(d)]; now={al.get(x,x) for x in mem('2027-01-01')}; print(d,len(M),len(now),'miss',[x for x in M if x not in sc.columns])
    a=pd.Series({x:(sc[x].iloc[-1]/sc[x][:d].iloc[-1]-1)*100 if x in sc.columns else (c[x].iloc[-1]/c[x][:d].iloc[-1]-1)*100 if x in c.columns else np.nan for x in M}).dropna(); print(len(a),a.mean(),a.median(),(a>-0.86).sum(),(a>-.86).mean())
