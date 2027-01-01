import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
q=pickle.load(open(W+'page_read.pkl','rb')); pc={c:i for i,c in enumerate(q['cols'])}
ix=np.array([pc.get(c,-1) for c in C]); print('mine not in page',[c for c,i in zip(C,ix) if i<0][:20],'page not in mine',[c for c in q['cols'] if c not in C][:20])
tot=0;big=[];memd=0;pd_=0;sd_=0
S2={}
for m,e in enumerate(ENDS[:-1]):
    a=q['at'][m]; assert q['dates'][a]==D[e-1],(q['dates'][a],D[e-1])
    i=e; mem=M[i+1 if i+1<n and D[i+1].day==1 else i]
    sc,z=scores(e,1,mem,'sd'); 
    if D[e]<pd.Timestamp('2010-01-01'): sc=np.where(hole(e-1)>30,np.nan,sc)
    ps=np.where(ix>=0,q['score'][m][ix],np.nan)
    both=np.isfinite(sc)&np.isfinite(ps); d=np.abs(sc-ps)
    oa=np.isfinite(sc)&~np.isfinite(ps); ob=~np.isfinite(sc)&np.isfinite(ps)
    near=(z['px']>=.8*z['hi'])&(z['px']>E50[e-1])&np.isfinite(sc)
    pp=np.where(ix>=0,q['passes'][m][ix],False)
    S2[str(D[e])[:10]]=(both.sum(),oa.sum(),ob.sum(),np.nanmax(d[both]),np.nanmean(d[both]),(near&~pp).sum(),(pp&~near).sum())
t=pd.DataFrame(S2,index=['both','mine only','page only','max diff','mean diff','pass mine only','pass page only']).T
pd.set_option('display.width',200); print(t.groupby(t.index.str[:4]).agg({'both':'mean','mine only':'mean','page only':'mean','max diff':'max','mean diff':'mean','pass mine only':'sum','pass page only':'sum'}).round(4))
t.to_csv(W+'cmpr.csv')
print(t.groupby(t.index.str[:4])[['max diff','mean diff']].agg({'max diff':'max','mean diff':'mean'}).round(4).T.to_string())
# places: near ties around 90 and 20
for e0,names in (('2023-05-31',['INGERRAND','RECLTD']),('2023-06-30',['INGERRAND','RECLTD']),('2005-11-30',['UNITECH']),('2005-10-31',['UNITECH'])):
    e=D.searchsorted(pd.Timestamp(e0),side='right')-1; m=ENDS.index(e); mem=M[i+1 if i+1<n and D[i+1].day==1 else i]; mem=M[e]
    sc,z=scores(e,1,mem,'sd'); ps=np.where(ix>=0,q['score'][m][ix],np.nan)
    for c in names:
        j=C.index(c); print(e0,c,'score mine',sc[j],'page',ps[j],'price/high mine',z['px'][j]/z['hi'][j],'page',z['px'][j]/q['high'][m][ix[j]],'e50 rel mine',z['px'][j]/E50[e-1,j],'page',z['px'][j]/q['e50'][m][ix[j]],'e200',z['px'][j]/E200[e-1,j],z['px'][j]/q['e200'][m][ix[j]])
    pas=(z['px']>=.8*z['hi'])&(z['px']>E50[e-1])&np.isfinite(sc)
    for c in names:
        j=C.index(c); print('  higher passers mine',(pas&(sc>sc[j])).sum(),'page',(q['passes'][m][ix]&(ix>=0)&(ps>ps[j])).sum())
for t_ in q['trades']:
    if t_[0] in('INGERRAND','RECLTD','UNITECH'): print(t_[0],[str(q['dates'][x])[:10] if x is not None else None for x in (t_[1],t_[2],t_[6])],t_[3],round(t_[4],3),t_[5],t_[7],t_[8],round(t_[9],2))
