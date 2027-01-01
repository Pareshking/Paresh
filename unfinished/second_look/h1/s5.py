import pandas as pd,json,numpy as np
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
c=pd.read_parquet(F+'nse_closes.parquet'); s=pd.read_parquet(F+'screener_prices.parquet'); sc=s.xs('Close',axis=1,level=1).ffill()
ntm=pd.read_csv(D+'nse_total_market.csv',parse_dates=['date']).set_index('date').close
bi=pd.read_csv(D+'benchmark_indices.csv',parse_dates=['date']); bi=bi.pivot_table(index='date',columns='index',values='close'); print(list(bi.columns)); print(bi.loc['2026-12-28':].T.to_string())
b=json.load(open(D+'record_books.json'))
def book(k,m,st):
    d=pd.DataFrame(b[k][m]['book']); d=d[(d['Period Start']==st)&(d['Weight %']>0)]; return d.set_index('Symbol')['Weight %']/100
def run(k,segs,last,newp):
    # segs: list of (start,weights)
    V=[];v=1.0
    for i,(st,w) in enumerate(segs):
        en=segs[i+1][0] if i+1<len(segs) else '2027-01-01'
        p=sc.loc[st:en,w.index]; 
        q=(p/p.iloc[0]*w).sum(axis=1)+(1-w.sum()); V.append(v*q if i==0 else (v*q).iloc[1:]); v=v*q.iloc[-1]
        endw=(p.iloc[-1]/p.iloc[0]*w)/q.iloc[-1]; print(k,st,en,'ret %.4f'%(q.iloc[-1]-1),'n',len(w))
    return pd.concat(V),endw
w1=book('750','2026-11','2026-10-01'); w2=book('750','2026-11','2026-11-02'); w3=book('750','2026-12','2026-12-01')
p=sc.loc['2026-12-01':'2026-12-31',w3.index]; q=(p/p.iloc[0]*w3); e=q.iloc[-1]/ (q.iloc[-1].sum()+1-w3.sum()); print(e.round(4).to_dict())
free=e[['CUPID','SHREEJISPG']].sum(); w4=e.drop(['CUPID','SHREEJISPG']); w4['GLENMARK']=free/2; w4['CRAFTSMAN']=free/2; print('free',free)
ser,endw=run('750',[('2026-10-01',w1),('2026-11-02',w2),('2026-12-01',w3),('2026-12-31',w4)],None,None)
print((endw*100).round(2).to_dict())
ser.to_pickle('ser750.pkl')
n=ntm.reindex(ser.index); print('days',len(ser), 'missing ntm',n.isna().sum())
x=ser/ser.iloc[0]; y=n/n.iloc[0]
print('since 1 Oct list',x.iloc[-1],'ntm',y.iloc[-1],'ntm since 30 Sep',ntm.iloc[-1]/ntm['2026-09-30'])
dd=x/x.cummax()-1; print('dd',dd.min(),dd.idxmin(),'now',dd.iloc[-1],'high',x.idxmax())
for h in (1,4,5,20): print(h,(x.iloc[-1]/x.iloc[-1-h]-1)*100,(y.iloc[-1]/y.iloc[-1-h]-1)*100)
r=x.pct_change();rm=y.pct_change(); print('ahead',(r>rm).sum(),r.notna().sum()); print('worst day',r.idxmin(),r.min(),rm[r.idxmin()])
g=(x-y)*100; print('gap min',g.idxmin(),g.min(),g.iloc[-1])
print('now below record',ntm.iloc[-1]/ntm.max()-1,ntm.idxmax())
