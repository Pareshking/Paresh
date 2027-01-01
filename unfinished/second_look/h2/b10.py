from base import *
exec(open('b2.py').read().split("def tab(src)")[0].split("sp=pd.read",1)[0]); 
sp=pd.read_parquet(F+'screener_prices.parquet'); sp.index=pd.to_datetime(sp.index); Z=sp.xs('Close',axis=1,level=1).combine_first(LONG)
r=pd.read_parquet(F+'rankings.parquet').set_index('Symbol').Industry
cl=pd.read_csv(D+'reference/nse_classification.csv').set_index('Symbol').Sector
al={'HEG':'HEGAM','ICICIPRULI':'ICICILIFE'}
def lab(s):
    for q in (s,al.get(s)):
        if q in r.index: return r[q]
    v=cl.get(s); return 'Oil Gas & Consumable Fuels' if v=='Oil, Gas & Consumable Fuels' else v
S=sorted(mem_at('2026-01-01')); a=((Z[S].ffill().iloc[-1]/Z.loc['2026-01-01',S]-1)*100).dropna(); g=a.groupby([lab(s) for s in a.index]); print('worse than -15 of 100:',g.agg(lambda x:round((x<-15).mean()*100)).sort_values().to_dict()); print('health',(g.get_group('Healthcare')<-15).sum())
# eta2
y=a.copy(); lb=pd.Series([lab(s) for s in a.index],index=a.index); w=np.log1p(y.clip(lower=-95)/100); print('R2 raw',1-sum(((x-x.mean())**2).sum() for _,x in y.groupby(lb))/((y-y.mean())**2).sum(),'log',1-sum(((x-x.mean())**2).sum() for _,x in w.groupby(lb))/((w-w.mean())**2).sum())
# whole sector 2026 by value, approx weights from current mcap/shares
mc=pd.read_csv(D+'nse_market_caps.csv').set_index('Symbol').MarketCap
M=sorted(mem_at('2025-12-31')); M2=[s for s in M if al.get(s,s) in mc.index]; m1=pd.Series({s:mc[al.get(s,s)] for s in M2}); L=LONG[M2].ffill(); m0=m1*L.loc['2025-12-31']/L.iloc[-1]; mE=m1*L.loc['2026-12-31']/L.iloc[-1]; lb=pd.Series({s:lab(s) for s in M2}); med=((L.loc['2026-12-31']/L.loc['2025-12-31']-1)*100).groupby(lb).median()
rows=[]
for k,ix in m0.groupby(lb).groups.items():
    ix=[i for i in ix if pd.notna(m0[i])]; t0,t1=m0[ix].sum(),mE[ix].sum(); big=m1[ix].idxmax(); o=[i for i in ix if i!=big]; rows.append((k,round((t1/t0-1)*100,1),round((mE[o].sum()/m0[o].sum()-1)*100,1) if o else None,big,round(m1[big]/m1[ix].sum()*100),round(med[k],1)))
for q in sorted(rows,key=lambda q:-q[4]): print(q)
# month mover by value
R=list(r.index); L=LONG[R]; x=pd.Series({s:mc.get(s) for s in R}); x0=x*L.loc['2026-12-01']/L.iloc[-1]; ch=((x.groupby(r).sum()/x0.groupby(r).sum()-1)*100).round(1); print('month whole value',ch.to_dict())
x9=x*LONG.loc['2026-09-30',R]/L.iloc[-1]; gain=(x-x9).sort_values(ascending=False); print('sum gain',gain.sum()/1e12,'ten',gain.head(10).sum()/gain.sum(),gain.head(10).index.tolist())
S=sorted(mem_at('2026-09-30')); b=((Z[S].ffill().iloc[-1]/Z.loc['2026-09-30',S]-1)*100); print('fin middle since 30 sep',b[[s for s in S if lab(s)=='Financial Services']].median())
print('mcap all',x.sum()/1e12, x.isna().sum())
# highs lows in 20 td
X=LONG[R]; hi=X.rolling(252,min_periods=1).max(); lo=X.rolling(252,min_periods=1).min(); H=(X>=hi*0.999).iloc[-20:].any(); Lw=(X<=lo*1.001).iloc[-20:].any()
for k in ('Healthcare','Power'): print(k,H[r==k].sum(),Lw[r==k].sum(),(r==k).sum())
print('19',(X>=hi*0.999).iloc[-20:].index[0])
# since record
S=sorted(mem_at('2024-09-26')); a=((Z[S].ffill().iloc[-1]/Z[S].loc['2024-09-26']-1)*100) if Z.index[0]<pd.Timestamp('2024-09-26') else None; print(a.groupby([lab(s) for s in S]).median().round(0).sort_values().to_dict())
