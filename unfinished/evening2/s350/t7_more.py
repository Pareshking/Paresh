from base import *
from src.loaders import own_test_tables as ott
b=Base('new'); T=ott.Tables.read(NEW+'own_test_tables.parquet'); ra=T.ratio(b.P.copy(),b.d,pd.Index(b.c)); cap=ott.company_values(b.px,ra).to_numpy(); cap=pd.DataFrame(cap).ffill(limit=5).to_numpy(); np.save(W+'cap.npy',cap.astype('float32')); np.save(W+'ratio.npy',ra)
real=b.P*ra
v=eh.join_value(rd(NEW+'nse_early_value.parquet'),rd(NEW+'nse_long_value.parquet'),b.c).reindex(b.d).fillna(0).rolling(21,min_periods=10).mean().to_numpy(); np.save(W+'val.npy',v.astype('float32'))
k=(b.M&np.isfinite(cap)).sum(1); print('members with a market value',{y:int(k[b.d.year==y].min()) for y in range(1999,2027,3)})
P,F,M=b.P,b.F,b.M; me=b.ends('1998-08-01'); dd=b.d
def fwd(i,n): return F[i+n]/F[i]-1 if i+n<len(F) else None
# shares under Rs 50 and above Rs 1,000
def low(since,to='2100'):
    a=[];d=[]
    for i in me:
        if i<0 or dd[i]<pd.Timestamp(since) or dd[i]>=pd.Timestamp(to) or i+252>=len(F): continue
        who=M[i]&b.fresh[i]&np.isfinite(real[i]); r=fwd(i,252); x,y,al=who&(real[i]<50),who&(real[i]>=1000),who
        if min(x.sum(),y.sum())<10: continue
        mn=np.nanmin(F[i:i+253],0)/F[i]-1
        a.append([(r[x]<=-.3).mean(),(r[y]<=-.3).mean(),(r[x]>=.3).mean(),(r[y]>=.3).mean(),(r[x]>=1).mean(),(r[y]>=1).mean(),r[x].mean()-r[al].mean(),np.median(r[x]),np.median(r[y]),x.sum()]); d.append(dd[i])
    a=np.array(a); return a,d
for s,t in (('1999-01-01','2010'),('2008-01-01','2016-12-31'),('2010','2018-07'),('2018-07','2100'),('2008','2100'),('1999','2100')):
    a,d=low(s,t); print('Rs 50',s[:4],t[:7],'lost 30%%: under 50 %.0f, over 1000 %.0f; gained 30%%: %.0f %.0f; doubled %.0f %.0f; middle %.0f %.0f; shares %d'%(*(a[:,:6].mean(0)*100),*(np.median(a[:,7:9],0)*100),a[:,9].mean()))
a,d=low('1999'); show('cheap (under Rs 50) less the average share, next year, points',d,a[:,6]*100,L=24); show('cheap less dear: lost 30%, points',d,(a[:,0]-a[:,1])*100,L=24); show('cheap less dear: gained 30%',d,(a[:,2]-a[:,3])*100,L=24)
# what everyone trades: 20 most traded, a year, against the index; ten giants
g={k:[] for k in ('t20i','t20a','t10i','d','ten','tena')}
for i in me:
    if i+252>=len(F) or not np.isfinite(b.ix[i]): continue
    who=M[i]&b.fresh[i]; t=np.where(who,v[i],-1).argsort()[::-1][:20]; r=fwd(i,252); ix=b.ix[i+252]/b.ix[i]-1; g['t20i'].append((r[t].mean()-ix)*100); g['t20a'].append((r[t].mean()-r[who].mean())*100); g['d'].append(dd[i])
    c=np.where(who&np.isfinite(cap[i]),cap[i],-1).argsort()[::-1][:10]; g['ten'].append((r[c].mean()-ix)*100); g['tena'].append((r[c].mean()-r[who].mean())*100)
show('20 most traded less the index, next year',g['d'],g['t20i'],L=24); show('20 most traded less the average share',g['d'],g['t20a'],L=24); show('ten largest less the index, next year',g['d'],g['ten'],L=24); show('ten largest less the average share',g['d'],g['tena'],L=24)
ye=[i for i in me if dd[i].month==12]; w=[]
for i,j in zip(ye[:-1],ye[1:]):
    if not np.isfinite(b.ix[i]): continue
    who=M[i]&b.fresh[i]; c=np.where(who&np.isfinite(cap[i]),cap[i],-1).argsort()[::-1][:10]; w.append((dd[j].year,(F[j][c]/F[i][c]-1).mean()-b.ix[j]/b.ix[i]+1))
print('ten largest trailed the index in %d of %d years since 2010; %d of %d before'%(sum(x<0 for y,x in w if y>=2010),sum(y>=2010 for y,x in w),sum(x<0 for y,x in w if y<2010),sum(y<2010 for y,x in w)))
# best size group leads again
S3=[]
for i,j in zip(ye[:-1],ye[1:]):
    who=M[i]&b.fresh[i]&np.isfinite(cap[i]); o=np.where(who,cap[i],-1).argsort()[::-1][:who.sum()]; r=F[j]/F[i]-1; S3.append((dd[j].year,[r[o[:100]].mean(),r[o[100:250]].mean(),r[o[250:]].mean()]))
ag=[(y1[0],int(np.argmax(y0[1])==np.argmax(y1[1]))) for y0,y1 in zip(S3[:-1],S3[1:])]; n=len(ag); k=sum(x for _,x in ag); from math import comb
print('best size group led again',k,'of',n,'chance',round(n/3,1),'luck',round(sum(comb(n,q)*(1/3)**q*(2/3)**(n-q) for q in range(k,n+1)),3),'halves',sum(x for y,x in ag if y<2013),sum(y<2013 for y,x in ag),'since 2018',sum(x for y,x in ag if y>=2018),sum(y>=2018 for y,x in ag))
# leaders of the last rise
x=b.ix; top=-1; falls=[]; pk=None; i0=int(np.nonzero(np.isfinite(x))[0][0]); m=i0; lo=i0; inn=False
for thr in (.25,.2):
    falls=[]; m=lo=i0; 
    for i in range(i0,len(x)):
        if x[i]>=x[m]:
            if x[lo]/x[m]-1<=-thr and lo>m: falls.append((m,lo))
            m=i; lo=i
        elif x[i]<x[lo]: lo=i
    if x[lo]/x[m]-1<=-thr: falls.append((m,lo))
    o=[]
    for m_,l_ in falls:
        if m_<252 or l_+252>=len(F): continue
        who=M[m_]&b.fresh[m_]&b.fresh[l_]&b.fresh[m_-252]; r0=pd.Series(F[m_]/F[m_-252]-1)[who]; r1=pd.Series(F[l_+252]/F[l_]-1)[who]; h=r0>=r0.quantile(.8); o.append((str(dd[m_].date()),str(dd[l_].date()),round(float(r0.rank().corr(r1.rank())),2),round(float((r1[h].mean()-r1[~h].mean())*100),0)))
    print('falls of %.0f%%'%(thr*100),o)
