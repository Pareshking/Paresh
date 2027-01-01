import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
import mine4 as mm
from mine4 import *
from h1 import B,K
d=json.load(open(W+'v2/new.json')); T=lambda s: pd.Timestamp(s)
Y=(T('2026-12-31')-T('1999-06-30')).days/365.25
mo=pd.DataFrame([m[:4] for m in d['months']],columns=['m','jan','dec','ix']); 
print('product of months a year',[round((((1+mo[c]/100).prod())**(1/Y)-1)*100,4) for c in('jan','dec','ix')])
yr=pd.DataFrame([x[:5] for x in d['years']],columns=['y','n','jan','dec','ix']); print('product of years ',[round((((1+yr[c]/100).prod())**(1/Y)-1)*100,4) for c in('jan','dec','ix')])
mo['y']=mo.m.str[:4].astype(int); q=mo.groupby('y')[['jan','dec','ix']].apply(lambda x:((1+x/100).prod()-1)*100); print('years against their months, most off',np.abs(q.values-yr[['jan','dec','ix']].values).max(0))
print('months ahead',(mo.jan>mo.ix).sum(),'of 330; last 36',(mo.jan>mo.ix).iloc[-36:].sum(),'losing years',(yr.jan<0).sum(),(yr.ix<0).sum(),'whole years index better',[int(a) for a in yr.y[(yr.ix>yr.jan)&(yr.y>1999)]])
sel=lambda a,b,c='jan': (((1+mo[c][(mo.m>=a)&(mo.m<=b)]/100).prod())**(12/((mo.m>=a)&(mo.m<=b)).sum())-1)*100
for a,b in (('2000-01','2026-12'),('2024-01','2026-12'),('2000-01','2009-12'),('1999-07','2013-02'),('2013-03','2026-12'),('1999-07','2009-12'),('2010-01','2026-12'),('2020-01','2026-12')): print(a,b,[round(sel(a,b,c),2) for c in ('jan','dec','ix')])
w=mo[mo.ix>2],mo[mo.ix.abs()<=2],mo[mo.ix<-2]; print('by market',[(len(a),round(a.jan.mean(),2),round(a.ix.mean(),2)) for a in w])
rat=(1+mo.jan/100)/(1+mo.ix/100); print('end ratio',round(rat.prod(),2),'without best 30',round(rat.sort_values().iloc[:-30].prod(),2))
L=rat.cumprod(); L.index=mo.m; print('lead at month ends',{k:round(L[k],2) for k in ('2024-06','2024-07','2025-11','2026-09','2026-10','2026-11','2026-12')},'best until 2024-12',L[:'2024-12'].idxmax(),round(L[:'2024-12'].max(),2),'best of all',L.idxmax(),round(L.max(),2))
# my own account
r=run(**{**B,'lock':K}); v=r['V']; b=pd.read_csv(R+'data/benchmarks.csv',parse_dates=['date']).set_index('date')['nifty500'].dropna()
def ay(s,a,e='2026-12-31'): s=s.loc[:e]; x=s.loc[:a].iloc[-1]; t0=s.loc[:a].index[-1]; return ((s.iloc[-1]/x)**(365.25/(s.index[-1]-t0).days)-1)*100
for a in('2021-12-31','2024-06-28'): print('OWN lead since',a,round(ay(v,a)-ay(b,a),2),'(rule',round(ay(v,a),2),'index',round(ay(b,a),2),')  page',d['J']['since'])
my=v.resample('YE').last().pct_change()*100; my.iloc[0]=(v.loc[:'1999-12-31'].iloc[-1]/100-1)*100; print('OWN years beside page',{int(a.year):(round(x,1),round(y,1)) for (a,x),y in zip(my.items(),yr.jan) if abs(x-y)>.8})
mm_=pd.concat([pd.Series([100.],[T('1999-06-30')]),v.iloc[1:]]).resample('ME').last().pct_change().dropna()*100; im=b.loc['1999-06-30':].resample('ME').last().pct_change().dropna()*100
print('OWN months ahead',int((mm_.values>im.values[:len(mm_)]).sum()),'last 36',int((mm_.values[-36:]>im.values[-36:]).sum()),'largest month gap to page',round(np.abs(mm_.values-mo.jan.values).max(),2))
cl=r['trades']; rs=np.array([t[3] for t in cl])*100; print('OWN purchases sold',len(cl),'won',int((rs>0).sum()),round(100*(rs>0).mean(),1),'middle',round(np.median(rs),2),'mean win',round(rs[rs>0].mean(),1),'mean loss',round(rs[rs<=0].mean(),1),'lost>20',int((rs<-20).sum()),'doubled',int((rs>100).sum()),' page',d['J']['buys'])
o=np.array(list(r['orders'].values())); print('OWN orders',o.sum(),'a year',round(o.sum()/27.5,1),'page',d['J']['ord']['all'],d['J']['ord']['year'],'months>=20',int((o.sum(1)>=20).sum()),d['J']['ord']['busy'])
print('OWN waits',len([w for w in r['waited'] if w[0]=='purchase']),len([w for w in r['waited'] if w[0]=='sale']),' page',d['J']['ord']['wait'],d['J']['ord']['money'])
