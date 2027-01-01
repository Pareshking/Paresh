from lib import *
q=pd.read_pickle('scr.pkl'); R=r.set_index('Symbol'); u=json.load(open('ui1.json')); got={x['sel']:set(x['rowsyms']) for x in u}
ix=pd.read_csv(D+'nse_total_market.csv',parse_dates=['date']).set_index('date').close
ixr={m:ix.iloc[-1]/ix[ix.index<=T-pd.DateOffset(months=m)].iloc[-1]-1 for m in (1,3,6,12)}; print('index',ixr)
e={}
def chk(k,v,m): 
    k=f'[data-k="{k}"][data-v="{v}"]'; w=set(m[m.fillna(False)].index); g=got[k]
    print(k,len(g),len(w),'OK' if g==w else ('DIFF',list(g-w)[:6],list(w-g)[:6]))
for a,b in (('c1','1M Return'),('c3','3M Return'),('c6','6M Return'),('c12','12M Return')):
    for v,t in (('u10',.1),('u25',.25),('u50',.5),('u100',1)):
        if f'[data-k="{a}"][data-v="{v}"]' in got: chk(a,v,R[b]>=t)
    chk(a,'d',R[b]<0)
for v in (2,5,10,20): chk('high',v,R['% High']>=-v)
chk('high','10-20',(R['% High']<-10)&(R['% High']>=-20)); chk('high','o20',R['% High']<-20)
for m,b in ((1,'1M Return'),(6,'6M Return'),(12,'12M Return')): chk('ahead',m,R[b]>ixr[m])
chk('rule','average',R['% 50 EMA']<=0); chk('rule','pass',(R['% 50 EMA']>0)&(R['% High']>=-20)); chk('moved','new',(R.Rank<=50)&(R['Rank (-1M)']>50)); chk('moved','left',(R.Rank>50)&(R['Rank (-1M)']<=50))
t=q.reindex(R.index)
# 50/50 passes usual
for v in (10,20,50): chk('sales',v,pd.to_numeric(t.sales)>=v); chk('profit',v,pd.to_numeric(t.profit)>=v)
chk('profit','d',pd.to_numeric(t.profit)<0)
print(t.profit_why.value_counts(),t.times_why.value_counts(), t.share_why.value_counts())
print(t[t.profit.isna()][['n','profit_why','np1','np0','share','share_why']].head(40).to_string())
