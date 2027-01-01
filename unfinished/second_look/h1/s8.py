import pandas as pd,json,numpy as np
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
s=pd.read_parquet(F+'screener_prices.parquet'); sc=s.xs('Close',axis=1,level=1); vol=s.xs('Volume',axis=1,level=1)
r=pd.read_parquet(F+'rankings.parquet').set_index('Symbol'); S=[x for x in r.index if x in sc.columns]; print(len(S))
ntm=pd.read_csv(D+'nse_total_market.csv',parse_dates=['date']).set_index('date').close
p=sc[S]; f=p.ffill()
print('dates around', [d for d in p.index if str(d)[:7]=='2026-01'][:4])
for d in ['2025-12-31','2026-01-01','2026-01-02','2026-09-30','2026-10-01','2026-11-02']:
    a=f.loc[d]; ch=(f.iloc[-1]/a-1)*100; ch=ch[p[:d].notna().any()]; i=(ntm.iloc[-1]/ntm.get(d,np.nan)-1)*100
    print(d,'n',len(ch.dropna()),'mean %.2f med %.2f idx %.2f beat %d %.1f%%'%(ch.mean(),ch.median(),i,(ch>i).sum(),(ch>i).mean()*100))
# 52w highs/lows
w=p.loc['2026-01-02':]; w2=p.iloc[-252:]; print('252 start',w2.index[0])
ph=(f.iloc[-1]/w2.max()-1)*100; pl=f.iloc[-1]<=w2.min(); n=w2.notna().sum()
print('at high',(ph>=0).sum(),'within .5',(ph>-.5).sum(),'lows',pl.sum(),'lows full yr',(pl&(n>=250)).sum(),'high full',((ph>=0)&(n>=250)).sum())
b=r['% High'].dropna(); print('bins',[int(((b<=-lo)&(b>-hi)).sum()) for lo,hi in [(0,10),(10,20),(20,30),(30,40),(40,50),(50,60),(60,70),(70,100)]])
e=f.ewm(span=200,adjust=False).mean().iloc[-1]; n2=p.notna().sum(); print('above200',(f.iloc[-1]>e).mean(),((f.iloc[-1]>e)[n2>=200]).mean())
br=pd.read_csv(D+'breadth_history.csv'); t=br[br.universe=='total_market']; print(t.tail(2).to_string()); 
for cc in ['hl252_lows','ema_200','above_200']: x=t[cc].dropna(); print(cc,x.iloc[-1],x.median(),x.quantile(.1),x.quantile(.9),(x>=x.iloc[-1]).mean())
# liquidity
val=(sc*vol)/1e7
L='ABDL ANANDRATHI ATHERENERG CRAFTSMAN DIVISLAB GLAND GLENMARK GREAVESCOT KOTAKBANK LAURUSLABS MBAPL PGIL PVRINOX SAILIFE SANSERA SHYAMMETL SIGMAADV SONACOMS THELEELA WELSPUNLIV SHUKRAMED ARYAMAN ALIVUS SYNCOMF BAFNAPH KABRAEXTRU NINSYS PANACHE SUNRAKSHAK APLLTD FINEORG AJAXENGG'.split()
print(pd.DataFrame({'m60':val[L].tail(60).median(),'m20':val[L].tail(20).median(),'mean20':val[L].tail(20).mean(),'mean60':val[L].tail(60).mean()}).round(2).T.to_string())
vx=pd.read_csv(D+'fear_bonds_cash.csv').vix.dropna(); print('vix med',vx.median(),vx.quantile([.1,.9]).tolist())
fp=pd.read_csv(D+'nsdl_fpi_daily.csv',parse_dates=['date']).set_index('date'); m=fp.equity_net.resample('ME').sum(); print(m['2026'].round(0).to_dict()); print('dec primary',fp.primary_net['2026-12'].sum(),'max month',m.nlargest(5).round(0).to_dict(), 'jan-nov',m['2026-01':'2026-11'].sum())
