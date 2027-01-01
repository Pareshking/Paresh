import pandas as pd
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
c=pd.read_parquet(F+'nse_closes.parquet'); s=pd.read_parquet(F+'screener_prices.parquet'); sc=s.xs('Close',axis=1,level=1)
L='ABDL ANANDRATHI ATHERENERG CRAFTSMAN DIVISLAB GLAND GLENMARK GREAVESCOT KOTAKBANK LAURUSLABS MBAPL PGIL PVRINOX SAILIFE SANSERA SHYAMMETL SIGMAADV SONACOMS THELEELA WELSPUNLIV'.split()
buy=dict(SHYAMMETL='2026-12-01',SANSERA='2026-03-02',LAURUSLABS='2026-06-01',SONACOMS='2026-08-03',DIVISLAB='2026-09-01',WELSPUNLIV='2026-10-01',SAILIFE='2026-11-02',ATHERENERG='2026-11-02',THELEELA='2026-11-02',MBAPL='2026-11-02',GLAND='2026-11-02',ANANDRATHI='2026-11-02',PVRINOX='2026-11-02',PGIL='2026-12-01',GREAVESCOT='2026-12-01',KOTAKBANK='2026-12-01',ABDL='2026-12-01',SIGMAADV='2026-12-01',GLENMARK='2026-12-31',CRAFTSMAN='2026-12-31')
r=pd.read_parquet(F+'rankings.parquet').set_index('Symbol')
rows=[]
for x in L:
    a=c[x].dropna(); b=a[buy[x]]; n=a['2027-01-01']; p=a['2026-12-31']; hi=a['2026-01-02':].max(); e200=a.ewm(span=200,adjust=False).mean().iloc[-1]; e50=a.ewm(span=50,adjust=False).mean().iloc[-1]
    hs=sc[x].dropna(); 
    rows.append([x,buy[x],b,n,(n/b-1)*100,(n/p-1)*100,(n/hi-1)*100,(0.8*hi/n-1)*-100,(n/e200-1)*100,(n/e50-1)*100,(1-min(e200,e50)/n)*100,len(c.loc[buy[x]:])-1, hs.iloc[-1], r.at[x,'Composite Rank'], r.at[x,'% High'],r.at[x,'52W High Date']])
print(pd.DataFrame(rows,columns='s buy paid now chg jan high room20 ab200 ab50 roomavg days scr crank pHigh hdate'.split()).round(2).to_string())
