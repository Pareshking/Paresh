import pandas as pd, json, numpy as np
b=json.load(open('site/data/backtest_page.json'))
w=b['w']; L=b['line']; print(w[0],w[-1],[x[0] for x in L],[x[-1] for x in L])
from datetime import date
def yrs(a,z): return (pd.Timestamp(z)-pd.Timestamp(a)).days/365.25
n=yrs('1999-06-30','2026-12-31'); print(n,[(x[-1]/100)**(1/n)-1 for x in L])
T=b['tax']; print('tax',[x[-1]/100 for x in T],[(x[-1]/100)**(1/n)-1 for x in T])
# nifty500 from reference
import glob,os
print(os.listdir('site/data/reference'),os.listdir('site/data/indices')[:60]); 
m=pd.read_csv('site/data/benchmark_indices.csv'); print(m.head(2),m.tail(2), m.columns.tolist())
m=pd.read_csv('site/data/benchmarks.csv'); print(m.head(2),m.tail(2))
# months product
mo=pd.DataFrame(b['months'],columns=['m','rule','old','ix']); mo['y']=mo.m.str[:4]
g=(1+mo[['rule','old','ix']]/100).groupby(mo.y).prod()-1; 
Y=b['years']; 
for r in Y: 
    a=g.loc[str(r[0])]*100
    if max(abs(a.rule-r[2]),abs(a.old-r[3]),abs(a.ix-r[4]))>.06: print('DIFF',r,a.tolist())
print('ok years'); tot=(1+mo[['rule','old','ix']]/100).prod(); print(tot.tolist())
print('months ahead',(mo.rule>mo.ix).sum(),(mo.rule>mo.ix)[-36:].sum(), (mo.rule==mo.ix).sum())
up=mo.ix>2; dn=mo.ix<-2; fl=~up&~dn
for q in(up,fl,dn): print(q.sum(),mo.rule[q].mean(),mo.ix[q].mean())
ex=(1+mo.rule/100)/(1+mo.ix/100); s=ex.sort_values(ascending=False); print('lead',ex.prod(),'wo 30 best',s[30:].prod()); print('ix wo its 30',(1+mo.ix/100).sort_values()[:-30].prod())
c=mo.groupby(mo.m.str[5:])[['rule','ix']].agg(['mean','count']);print(c)
q=mo[mo.y<'2010'];
def ann(d,c): return ((1+d[c]/100).prod()**(12/len(d))-1)*100
for nme,d in {'before 2013-03':mo[mo.m<'2013-03'],'since':mo[mo.m>='2013-03'],'<2010':q,'>=2010':mo[mo.y>='2010'],'<2020':mo[mo.y<'2020'],'>=2020':mo[mo.y>='2020'],'2000-':mo[mo.y>='2000'],'last3':mo[-36:],'2022-':mo[mo.y>='2022'],'2024-07-':mo[mo.m>='2024-07']}.items(): print(nme,len(d),[round(ann(d,x),2) for x in('rule','old','ix')])
