import pandas as pd,sys
d=pd.read_csv(sys.argv[1]+'/pp.csv'); d=d[d.lender.isna()|(d.lender==False)|(d.lender.astype(str)=='False')]
e=d[d.without.notna()&d.ex4.notna()].copy(); e['r']=e.ex4/e.biz
print('non-lenders with times',len(e),'off >1%',(abs(e.r-1)>.01).sum(),'>3%',(abs(e.r-1)>.03).sum())
for k,g in e.groupby(e.asfiled4>0): print('has odd-tax quarter',k,len(g),'off>1%',(abs(g.r-1)>.01).sum(),'off>3%',(abs(g.r-1)>.03).sum())
x=e[(e.asfiled4==0)&(abs(e.r-1)>.01)]; print(x.assign(r=x.r.round(3))[['s','biz','ex4','r']].head(40).to_string())
