from base import *
b=pd.read_csv(D+'benchmarks.csv',parse_dates=['date']).set_index('date'); s=b.nifty500.dropna(); print(s.index[0],len(s)); print(b.source.value_counts().to_dict())
# waits
def waits(s):
    out=[];pk=s.iloc[0];pd0=s.index[0];lo=pk;ld=pd0
    for d,v in s.items():
        if v>=pk:
            if (d-pd0).days>200: out.append((pd0.date(),d.date(),round((d-pd0).days/30.44,1),round((lo/pk-1)*100,1),ld.date()))
            pk=v;pd0=d;lo=v
        elif v<lo: lo=v;ld=d
    out.append((pd0.date(),'open',round((s.index[-1]-pd0).days/30.44,1),round((lo/pk-1)*100,1),ld.date())); return out
for w in waits(s): print(w)
# yearly
py=s.groupby(s.index.year).last(); 
def deep(y,s=s):
    q=s[str(y)]; p0=s[:str(y-1)].iloc[-1] if y>s.index[0].year else q.iloc[0]; q=pd.concat([pd.Series([p0]),q]); return (q/q.cummax()-1).min()*100
yr={y:(round((py[y]/py[y-1]-1)*100,1),round(deep(y),1)) for y in py.index[1:]}; print(yr)
full=[y for y in yr if 2000<=y<=2026]; dd=[yr[y][1] for y in full]; print('median deep 2000-26',np.median(dd),'>=10',sum(x<=-10 for x in dd),'ended up',sum(yr[y][0]>0 for y in full if yr[y][1]<=-10), 'deepest',min(dd),'mildest',max(dd))
# 15% below record
pk=s.cummax(); u=s/pk-1; ep=[];cur=None
for d in s.index:
    if u[d]==0: cur=None
    elif u[d]<=-.15 and cur is None: cur=d; ep.append(d)
for d in ep:
    rec=pk[d]; aft=s[d:]; nx=aft[aft>rec]; e=nx.index[0] if len(nx) else s.index[-1]; lo=s[d:e].min(); print(d.date(),'rec',s[:d][s[:d]==rec].index[-1].date(),'further',round((lo/s[d]-1)*100,1),'1y',round((s.asof(d+pd.DateOffset(years=1))/s[d]-1)*100,1),'new',e.date() if len(nx) else None)
# looks
r1=s.pct_change().dropna(); print('down days',(r1<0).mean()); 
for y in (1,5):
    q=pd.Series({d:s.asof(d+pd.DateOffset(years=y))/v-1 for d,v in s.items() if d+pd.DateOffset(years=y)<=s.index[-1]}); print(y,(q<0).mean())
# month-end starts
m=s.resample('ME').last(); 
for k in (1,2,3,4,5,6,7,10):
    z=(m.shift(-12*k)/m-1)[lambda x:x.index<=pd.Timestamp('2026-12-31')-pd.DateOffset(years=k)+pd.Timedelta(days=3)].dropna(); print(k,len(z),round((z<0).mean()*100,1),round(z.median()*100,1),round(z.min()*100,1))
