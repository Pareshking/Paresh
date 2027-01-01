from lib import *
import os
for f in ('actions','full_extra'):
    d=pd.read_parquet(D+f'nse_prices/{f}.parquet'); print(f,d.shape,d.index[:2],d.index[-2:],list(d.columns)[:12]); print(d.tail(3).iloc[:,:12].to_string())
print(open(D+'nse_prices/notes.json').read()[:1500])
cb=pd.read_csv(D+'closes_beside.csv').set_index('symbol'); print(len(cb)); 
n=[s for s in rn.Symbol if s not in c]; print(len(n),[s for s in n if s in cb.index],[s for s in n if s not in cb.index])
x=cb['2027-01-01']; allsym=set(r.Symbol)|set(r1.Symbol)|set(rn.Symbol); print(len(allsym))
t=pd.DataFrame({'S':S.loc[T],'cb':x}).loc[lambda q:q.index.isin(allsym)]; print('have cb',t.cb.notna().sum(),'diff',t[((t.S/t.cb-1).abs()>1e-4)])
rem=[s for s in allsym if s not in c and s not in cb.index]; print('neither',rem)
at=pd.read_csv(D+'at_limit.csv'); print(at.groupby('date').size()); z=at[(at.date=='2027-01-01')&(at.side=='L')]; print(len(z), z[z.symbol.isin(allsym)].to_string())
