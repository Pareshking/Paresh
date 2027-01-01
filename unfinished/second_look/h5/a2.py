import json,numpy as np,pandas as pd
b=json.load(open('site/data/backtest_page.json'))
mo=pd.DataFrame(b['months'],columns=['m','rule','old','ix']); r=1+mo.rule.values/100; x=1+mo.ix.values/100
for cost in(.003,.0015):
    V=1;inn=True;sw=0
    for i in range(12,330):
        want=np.prod(r[i-12:i])>=np.prod(x[i-12:i])
        if want!=inn: V*=1-cost; sw+=1; inn=want
        V*=r[i] if inn else x[i]
    n=318/12; print('leave',round((V**(1/n)-1)*100,2),'switches',sw,'stay',round((np.prod(r[12:])**(1/n)-1)*100,2),round((np.prod(x[12:])**(1/n)-1)*100,2))
rng=np.random.default_rng(1); yr=mo.m.str[:4].values
for nm,bl in {'year blocks by calendar':[np.where(yr==y)[0] for y in sorted(set(yr))]}.items():
    out=[]
    for _ in range(10000):
        idx=np.concatenate([bl[k] for k in rng.integers(0,len(bl),30)])[:330]; a=np.prod(r[idx])**(12/330)-1; c=np.prod(x[idx])**(12/330)-1; out.append((a*100,(a-c)*100))
    print(nm,np.percentile(out,[5,50,95],axis=0).round(1))
# 12-month moving blocks
out=[];
for _ in range(10000):
    s=rng.integers(0,330,28); idx=np.concatenate([(np.arange(k,k+12))%330 for k in s])[:330]; a=np.prod(r[idx])**(12/330)-1; c=np.prod(x[idx])**(12/330)-1; out.append((a*100,(a-c)*100))
print('12m blocks',np.percentile(out,[5,50,95],axis=0).round(1))
o1=np.array(out)
# ahead after 1,3,5,10 yrs, all stays / none left
for h in(12,36,60,120):
    s=[np.concatenate([(np.arange(k,k+12))%330 for k in rng.integers(0,330,h//12)]) for _ in range(4000)]
    d=[np.sum(np.log(r[i])-np.log(x[i])) for i in s]; m=np.mean(np.log(r)-np.log(x)); d0=[q-m*h for q in d]; dh=[q-m*h/2 for q in d]
    print(h,'all',np.mean(np.array(d)>0),'none',np.mean(np.array(d0)>0),'half',np.mean(np.array(dh)>0))
print(b['expect'])
