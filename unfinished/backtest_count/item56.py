import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
print('2022-02-01 in prices', pd.Timestamp('2022-02-01') in D, P.loc['2022-01-28':'2022-02-03',['SUZLON','POWERINDIA','RELIANCE']].round(2).to_string())
d=json.load(open(R+'data/backtest_page.json')); T=27.5; print('years',(pd.Timestamp('2026-12-31')-pd.Timestamp('1999-06-30')).days/365.25)
mo=pd.DataFrame(d['months'],columns=['m','jan','dec','ix']); 
Y=(pd.Timestamp('2026-12-31')-pd.Timestamp('1999-06-30')).days/365.25
for c in('jan','dec','ix'): g=(1+mo[c]/100).prod(); print('product of months',c,round(g,4),'a year',round((g**(1/Y)-1)*100,4))
yr=pd.DataFrame([x[:9] for x in d['years']]); print(yr.head(3).to_string(),yr.tail(2).to_string())
for c,i in(('jan',2),('dec',3),('ix',4)): print('product of years',c,round((1+yr[i]/100).prod(),4))
# months inside years
mo['y']=mo.m.str[:4]; q=mo.groupby('y')[['jan','dec','ix']].apply(lambda x:((1+x/100).prod()-1)*100); print('largest gap year vs its months', (q.values-yr[[2,3,4]].values).__abs__().max(0))
print('months ahead',(mo.jan>mo.ix).sum(),'of last 36',(mo.jan>mo.ix).iloc[-36:].sum(),'dec',(mo.dec>mo.ix).sum(),'losing years',(yr[2]<0).sum(),(yr[4]<0).sum(),'index better whole years',((yr[4]>yr[2])&(yr[0]>1999)).sum(),[int(a) for a in yr[0][(yr[4]>yr[2])]])
# index from benchmarks.csv and nse file
b=pd.read_csv(R+'data/benchmarks.csv',parse_dates=['date']).set_index('date')['nifty500'].dropna(); v=b.loc['1999-06-30':'2026-12-31']; dd=v/v.cummax()-1
print('index own: first',v.iloc[0],v.iloc[-1],'x',round(v.iloc[-1]/v.iloc[0],4),'a year',round(((v.iloc[-1]/v.iloc[0])**(1/Y)-1)*100,3),'fall',round(dd.min()*100,3),dd.idxmin().date(),v.loc[:dd.idxmin()].idxmax().date(),'from 2010',round(((v.iloc[-1]/v.loc['2009-12-31'])**(1/17)-1)*100,3))
h=pd.read_parquet(R+'data/nse_indices_history.parquet'); k=h[h.key=='nifty_500'] if (h.key=='nifty_500').any() else h[h.key.str.contains('500')]; print(k.key.unique()[:10]); k=k.set_index('date')['close']; x=(k/b.reindex(k.index)-1).abs(); print('NSE file against benchmarks: days',x.notna().sum(),'max diff',x.max())
g=v.iloc[-1]/v.iloc[0]
for t in(.125,.13): print('index tax at end',t,round(((g-(g-1)*t)**(1/Y)-1)*100,3),round(((v.iloc[-1]/v.loc['2009-12-31']-(v.iloc[-1]/v.loc['2009-12-31']-1)*t)**(1/17)-1)*100,3),'1 lakh',round(g-(g-1)*t,2))
print('page ix',d['F']['ix'],d['F']['ixtax'],d['F']['ixlakh'],d['F']['ix10'],d['F']['ix30'])
tr=pd.read_csv(R+'data/reference/nse/index_total_return.csv'); print(tr.head(3).to_string()); print(tr.tail(2).to_string())
w=mo[mo.ix>2],mo[mo.ix.abs()<=2],mo[mo.ix<-2]; print([(len(a),round(a.jan.mean(),2),round(a.ix.mean(),2)) for a in w])
rat=((1+mo.jan/100)/(1+mo.ix/100)); print('end ratio',rat.prod(),'without best 30',rat.sort_values().iloc[:-30].prod()); ix30=(1+mo.ix/100).sort_values().iloc[:-30].prod(); print('index w/o best 30',ix30)
