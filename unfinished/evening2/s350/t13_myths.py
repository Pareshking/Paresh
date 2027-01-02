from base import *
b=Base('new'); r=pd.read_pickle(W+'react.pkl'); i,j=r.i.to_numpy(),r.j.to_numpy(); F,ix=b.F,b.ix; n=len(F)
def avg(k,H):
    o={}
    for q in np.unique(k):
        o[q]=np.nanmean((F[q+H]/F[q]-1)[b.M[q]&b.fresh[q]]) if q+H<n else np.nan
    return np.array([o[q] for q in k])
def fwd(i,j,H): 
    e=np.minimum(i+H,n-1); x=F[e,j]/F[i,j]-1; x[i+H>=n]=np.nan; return x
q=r.quarter_end; seas=lambda x,g: pd.Series(x,index=q.to_numpy()).groupby(level=0).mean()
def bys(nm,x,k,k2=None,L=4,mn=5):
    """by season: mean of x in group k (less group k2)"""
    d=pd.DataFrame(dict(q=q.to_numpy(),x=x,k=k,z=(k2 if k2 is not None else False))); d=d[np.isfinite(d.x)]; a=d[d.k].groupby('q').x.agg(['mean','size']); o=a['mean'][a['size']>=mn]
    if k2 is not None: c=d[d.z].groupby('q').x.agg(['mean','size']); o=(o-c['mean'][c['size']>=mn]).dropna()
    show(nm,o.index,o.to_numpy(),L=L)
# 1 hold through results: from two days before to five after (seven sessions) against the average share of the same days
a=i-2; x=(F[np.minimum(i+5,n-1),j]/F[a,j]-1-avg(a,7))*100; x[i+5>=n]=np.nan; bys('hold through results, 7 sessions, v the average share',x,np.ones(len(r),bool))
x2=(F[np.minimum(i+5,n-1),j]/F[a,j]-ix[np.minimum(i+5,n-1)]/ix[a])*100; x2[i+5>=n]=np.nan; bys('   v the index',x2,np.ones(len(r),bool))
# 2 told at a weekend or Friday after hours
t=r.told.dt; late=(t.dayofweek==4)&((t.hour*60+t.minute)>=930)|(t.dayofweek>=5); late=late.to_numpy(); m=r.move.to_numpy(); bys('told Friday night or at a weekend less the rest, reaction',m,late,~late)
# 3 someone knows before: rise in the ten sessions before, fifth of it, and the reaction
pre=(F[i-1,j]/F[i-11,j]-ix[i-1]/ix[i-11])*100; pr=pd.Series(pre).groupby(q.to_numpy()).rank(pct=True).to_numpy(); bys('best less worst fifth of the two weeks before, reaction',m,pr>.8,pr<=.2)
lk=pd.DataFrame(dict(q=q.to_numpy(),a=pre,m=m)).groupby('q').apply(lambda g:g.a.rank().corr(g.m.rank())*100 if len(g)>=100 else np.nan).dropna(); show('   link x100',lk.index,lk.to_numpy(),L=4)
# 4 later than last year
r['day']=(r.told-r.quarter_end).dt.days; ly=r[['share','quarter_end','day']].copy(); ly['quarter_end']=(ly.quarter_end+pd.DateOffset(years=1))+pd.offsets.MonthEnd(0); z=r.reset_index(drop=True).merge(ly.rename(columns={'day':'ly'}),on=['share','quarter_end'],how='left'); dl=(z.day-z.ly).to_numpy(float); bys('told 7 or more days later than last year less the rest, reaction',m,dl>=7,(dl<7))
f60=(fwd(i,j,60)-avg(i,60))*100; bys('   the next 60 sessions',f60,dl>=7,dl<7)
# 5 strong shares punished harder (past year less month) after a bad day
st=F[i-22,j]/F[np.maximum(i-253,0),j]-1; sr=pd.Series(st).groupby(q.to_numpy()).rank(pct=True).to_numpy(); bys('strong fifth less middle fifth, reaction',m,sr>.8,(sr>.4)&(sr<=.6)); bys('   fell over 5% on the day, in 100',(m<-5)*100.,sr>.8,(sr>.4)&(sr<=.6))
bad=m<=-5; f250=(fwd(i,j,250)-avg(i,250))*100; bys('strong share after a 5% bad day, next 60 v average share',f60,bad&(sr>.8),mn=3)
# 6 jump of 10% and fall of 10%, next year
bys('after a jump of 10% or more on results day, next year',f250,m>=10,mn=3,L=4); bys('after a fall of 10% or more, next year',f250,m<=-10,mn=3,L=4)
k=(m>=10)&np.isfinite(f250); e=np.minimum(i+250,n-1); print('jump of 10%%: %d cases, higher a year later %.0f in 100, beat index %.0f; any share %.0f'%(k.sum(),(F[e,j]/F[i,j]>1)[k].mean()*100,((F[e,j]/F[i,j]>ix[e]/ix[i])[k]).mean()*100,((F[e,j]/F[i,j]>ix[e]/ix[i])[np.isfinite(f250)]).mean()*100))
# 7 a good season lifts the market next: share of companies beating the index on the day / mean reaction v index next 60 sessions from season's end (60th day after quarter end)
g=r.groupby('quarter_end').agg(m=('move','mean'),up=('move',lambda v:(v>0).mean()*100),n=('move','size'),last=('i',lambda v:int(np.quantile(v,.95)))); g=g[g.n>=100]; g['y']=[(ix[k+60]/ix[k]-1)*100 if k+60<n else np.nan for k in g['last']]; g=g.dropna()
for c in ('m','up'): print('good season -> index next 60 sessions, link of',c,round(g[c].rank().corr(g.y.rank()),2),'n',len(g),'halves',[round(h[c].rank().corr(h.y.rank()),2) for h in (g.iloc[:len(g)//2],g.iloc[len(g)//2:])])
rg=np.random.default_rng(2); print('   luck: a link at least as large by circular shifts', np.mean([abs(g.up.rank().corr(pd.Series(np.roll(g.y.to_numpy(),s),g.index).rank()))>=abs(g.up.rank().corr(g.y.rank())) for s in range(1,len(g))]).round(2))
# profits
p=pd.read_csv(R+'/data/reference/screener_quarters.csv',parse_dates=['quarter_end'],usecols=['symbol','quarter_end','net_profit']).dropna().drop_duplicates(['symbol','quarter_end']); lyp=p.copy(); lyp['quarter_end']=lyp.quarter_end+pd.DateOffset(years=1)+pd.offsets.MonthEnd(0); p=p.merge(lyp.rename(columns={'net_profit':'ly'}),on=['symbol','quarter_end']); p['g']=np.where(p.ly>0,p.net_profit/p.ly-1,np.nan)
z=r.reset_index(drop=True).merge(p.rename(columns={'symbol':'share'}),on=['share','quarter_end'],how='left'); gr=z.g.to_numpy(); ks=np.isfinite(gr); rk=pd.Series(gr).groupby(q.to_numpy()).rank(pct=True).to_numpy(); print('profit growth known for',ks.sum(),'results in',q[ks].nunique(),'seasons')
bys('FAST PROFIT GROWERS fastest less slowest fifth, next 60',f60,rk>.8,rk<=.2,L=2); bys('   fastest alone v average share',f60,rk>.8,L=2); bys('   the day itself',m,rk>.8,rk<=.2,L=2)
e=np.minimum(i+60,n-1); d=pd.DataFrame(dict(q=q.to_numpy(),x=f60,rk=rk)).dropna(); o=d[d.rk>.8].groupby('q').x.mean()-d[d.rk<=.2].groupby('q').x.mean(); print(o.round(1).to_dict())
# a later date and lower profit
dn=(z.net_profit<z.ly).to_numpy(float); dn[~np.isfinite(z.ly)]=np.nan
bys('profit was down, told later than last year less the rest, in 100',dn*100,dl>=7,dl<7,L=2); bys('profit was down, weekend less weekday, in 100',dn*100,late,~late,L=2)
# costly shares after profit fell: profit yield of last four quarters before
print('down and told late',np.nanmean(dn[dl>=7]).round(2),np.nanmean(dn[dl<7]).round(2))
