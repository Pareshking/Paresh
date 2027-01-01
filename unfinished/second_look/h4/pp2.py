import pandas as pd,sys,json
a=pd.read_csv(sys.argv[1]+'/pp.csv').set_index('s');b=pd.read_csv(sys.argv[2]+'/pp.csv').set_index('s')
ch=[s for s in a.index if str(a.without[s])!=str(b.without[s]) or str(a.why[s])!=str(b.why[s])]
t=pd.DataFrame({'was':a.without,'now':b.without,'whywas':a.why,'whynow':b.why,'asf':b.asfiled4,'ex4':b.ex4,'biz':b.biz,'bizwas':a.biz}).loc[ch]
print('moved',len(ch),'without an odd quarter in the chart',(t.asf==0).sum()); print(t.assign(px_ex=(t.biz/t.ex4).round(3)).round(2).drop(columns=['ex4','biz','bizwas']).to_string())
m,n=(json.load(open(x+'/middle.json')) for x in sys.argv[1:3]); print({k:(m[k],n[k]) for k in m if m[k]!=n[k]})
