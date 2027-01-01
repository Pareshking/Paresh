import pandas as pd
def g(d):
    t=pd.read_csv(d+'/pp.csv').set_index('s'); t=t[(t.lender==False)&t.without.notna()&t.ex4.notna()]; t['r']=t.ex4/t.biz-1; return t
b=g('g3'); base=b[(b.asfiled4==0)]
for d in ('g3','g8','g9'):
    t=g(d); t=t[t.asfiled4==0]; print(d,len(t),'over1',(t.r.abs()>.01).sum(),'over3',(t.r.abs()>.03).sum())
a,c=pd.read_csv('g3/pp.csv').set_index('s'),pd.read_csv('g9/pp.csv').set_index('s')
m=(a.ex4-c.ex4).abs()>.005*a.ex4.abs(); print('chart moved',m.sum(), 'times moved',(a.without.fillna(0)-c.without.fillna(0)).abs().gt(1e-9).sum()); print(pd.DataFrame({'was':a.ex4,'now':c.ex4,'biz':a.biz})[m].round(3).to_string())
