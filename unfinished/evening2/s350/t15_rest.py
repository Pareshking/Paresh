from base import *
b=Base('new'); F,ix,M=b.F,b.ix,b.M&b.fresh; n=len(F); cap=np.load(W+'cap.npy'); pos={c:k for k,c in enumerate(b.c)}
def events(nm,i,j,H,L=12):
    """events at row i, share j (known by then): the next H rows less the average share of that day, blocks of L months"""
    i,j=np.asarray(i),np.asarray(j); k=(i+H<n); i,j=i[k],j[k]; k=M[i,j]; i,j=i[k],j[k]; f=F[i+H,j]/F[i,j]-1; fx=ix[i+H]/ix[i]-1; av,be,ls={}, {}, {}
    for q in np.unique(i): w=F[q+H][M[q]]/F[q][M[q]]-1; av[q],be[q],ls[q]=np.nanmean(w),np.mean(w>ix[q+H]/ix[q]-1),np.mean(w<=-.3)
    x=(f-np.array([av[q] for q in i]))*100; d=b.d[i]; m=pd.PeriodIndex(d,freq='M'); g=pd.DataFrame(dict(m=m,x=x)).groupby('m').x.agg(['sum','size']).reindex(pd.period_range(m.min(),m.max(),freq='M'),fill_value=0); a,c=g['sum'].to_numpy(),g['size'].to_numpy(float); T=len(a); rg=np.random.default_rng(6); z=((rg.integers(0,T,(4000,T//L+1))[:,:,None]+np.arange(L))%T).reshape(4000,-1)[:,:T]; w=a[z].sum(1)/np.maximum(c[z].sum(1),1)
    s=np.argsort(d.to_numpy(),kind='stable'); h1,h2=x[s][:len(x)//2].mean(),x[s][len(x)//2:].mean(); mm=lambda k:x[k].mean() if k.any() else np.nan
    print(f'{nm:52s} n {len(x)} {x.mean():+.1f} [{np.percentile(w,2.5):+.1f},{np.percentile(w,97.5):+.1f}] p {2*min((w<=0).mean(),(w>0).mean()):.3f} halves {h1:+.1f} {h2:+.1f} <2010 {mm(d<EARLY):+.1f} 10-18 {mm((d>=EARLY)&(d<MID)):+.1f} 2018+ {mm(d>=pd.Timestamp("2018")):+.1f}; beat index {np.mean(f>fx)*100:.0f} v {np.mean([be[q] for q in i])*100:.0f}; lost 30% {np.mean(f<=-.3)*100:.0f} v {np.mean([ls[q] for q in i])*100:.0f}')
    return i,j,f
# 1 a company buying back shares: the count of shares falls by 0.5% to 25%
q=pd.read_csv(R+'/nse_index_rebuild/shares/counts.csv',parse_dates=['from']).sort_values(['ticker','from']); q['c']=q.groupby('ticker').shares.pct_change(fill_method=None); u=q[(q.c<=-.005)&(q.c>=-.25)&(q.source!='split_or_bonus')&q.ticker.isin(pos)].copy(); u['lag']=np.where(u.source.str.startswith('yearly'),180,10); u['i']=b.d.searchsorted(u['from']+pd.to_timedelta(u.lag,unit='D')); u=u[(u.i<n)]; 
y=u.source.str.startswith('yearly'); events('bought back shares (count down 0.5-25%), a year',u.i,u.ticker.map(pos),252); k=~y; events('   dated to the day only',u.i[k],u.ticker.map(pos)[k],252); k=u['from']>='2010'; events('   since 2010',u.i[k],u.ticker.map(pos)[k],252); k=(u.c<=-.01); events('   by 1% or more',u.i[k],u.ticker.map(pos)[k],252)
# 2 a sudden crowd: this month's traded value five times or more the average of the year before
v=eh.join_value(rd(NEW+'nse_early_value.parquet'),rd(NEW+'nse_long_value.parquet'),b.c).reindex(b.d).fillna(0).to_numpy(); cs=np.vstack([np.zeros(v.shape[1]),np.cumsum(v,0)]); I,J=[],[]; rise=[]
for e in b.ends('1999-01-01'):
    now=(cs[e+1]-cs[e-20])/21; was=(cs[e-20]-cs[max(e-272,0)])/252; w=np.nonzero(M[e]&(was>0)&(now>=5*was))[0]; I+= [e]*len(w); J+=list(w); rise+=list(F[e,w]/F[e-21,w]-1)
print('crowd: had risen %.0f%% that month'%(np.nanmean(rise)*100)); events('a sudden crowd (5 times the usual trade), 3 months',I,J,63,6); events('   a year',I,J,252)
# 3 Rs 1 lakh crore (cap in crore)
I,J=[],[]; back=ok=0
for j in np.nonzero(np.nanmax(np.where(np.isfinite(cap),cap,0),0)>=1e5)[0]:
    w=np.nonzero(cap[:,j]>=1e5)[0][0]
    if w<30 or not (cap[:w,j]>0).any(): continue
    if w+252<n: ok+=1; back+=np.nanmin(cap[w+1:w+253,j])<1e5; I.append(w); J.append(j)
print('first time at Rs 1 lakh crore:',ok,'slipped below again within a year: %.0f in 100'%(100*back/ok),'; above it on the last day',int((cap[-1]>=1e5).sum())); events('after the first Rs 1 lakh crore, a year',I,J,252)
# 4 moved to delivery only, shares of the price file, any size
p=pd.read_parquet(NEW+'nse_raw_pack.parquet',columns=['date','mkt','series','symbol']); p=p[(p.mkt=='N')&p.series.isin(['BE','BZ','EQ'])&p.symbol.isin(pos)]; p['date']=pd.to_datetime(p.date); i=b.d.get_indexer(p.date); g=i>=0; be=np.zeros(F.shape,bool); eq=np.zeros(F.shape,bool); jj=p.symbol.astype(str).map(pos).to_numpy(); k=(p.series!='EQ').to_numpy(); be[i[g&k],jj[g&k]]=True; eq[i[g&~k],jj[g&~k]]=True
c=np.vstack([np.zeros(F.shape[1]),np.cumsum(eq,0)]); I,J=[],[]
for a in range(260,n-252):
    w=np.nonzero(be[a]&~be[a-1]&(c[a]-c[a-60]>=55))[0]; I+=[a]*len(w); J+=list(w)
I,J=np.array(I),np.array(J); f=F[I+252,J]/F[I,J]-1; fr=b.fresh; base={q:np.mean((F[q+252]/F[q]-1)[fr[q]]<=-.3) for q in np.unique(I)}
lr=pd.DataFrame(np.log(np.where(F>0,F,np.nan))).diff().rolling(120,min_periods=80).std().to_numpy(); eqj=[]
for q,s,ff in zip(I,J,f):
    w=np.nonzero(fr[q]&np.isfinite(lr[q])&~be[q])[0]; z=w[np.argsort(abs(lr[q,w]-lr[q,s]))[:20]]; eqj.append(np.mean(F[q+252,z]/F[q,z]-1<=-.3))
h=b.d[I]<b.d[I][len(I)//2]; print('moved to delivery only',len(I),'lost 30%%: %.0f v any %.0f v equally jumpy %.0f; halves %.0f v %.0f, %.0f v %.0f'%((f<=-.3).mean()*100,np.mean([base[q] for q in I])*100,np.mean(eqj)*100,(f[h]<=-.3).mean()*100,np.mean(np.array(eqj)[h])*100,(f[~h]<=-.3).mean()*100,np.mean(np.array(eqj)[~h])*100))
# 5 small companies dear: price to book of the small-company index over that of the large, against its next year less the large
h=pd.read_parquet(R+'/data/nse_indices_history.parquet'); h['date']=pd.to_datetime(h.date)
for s,l in (('nifty_smallcap_250','nifty_100'),('nifty_smallcap_250','nifty_50'),('nifty_smallcap_100','nifty_50'),('nifty_midcap_100','nifty_50'),('nifty_midcap_150','nifty_100')):
    for what in ('pb','pe'):
        w=h[h.key.isin([s,l])].pivot_table(index='date',columns='key',values=[what,'close'],aggfunc='last').dropna(); q=w[what][s]/w[what][l]; rel=w['close'][s]/w['close'][l]; y=rel.shift(-250)/rel-1; d=pd.DataFrame(dict(q=q,y=y*100)).dropna(); d=d[~d.index.to_period('M').duplicated(keep='last')]; lk=d.q.rank().corr(d.y.rank()); hh=[x.q.rank().corr(x.y.rank()) for x in (d.iloc[:len(d)//2],d.iloc[len(d)//2:])]; r=[abs(d.q.rank().corr(pd.Series(np.roll(d.y.to_numpy(),k),d.index).rank()))>=abs(lk) for k in range(6,len(d)-6)]
        up=d.q>d.q.median(); print(f'{s} / {l} {what}: months {len(d)} from {d.index[0].date()} link {lk:+.2f} halves {hh[0]:+.2f} {hh[1]:+.2f}; dear half next year {d.y[up].mean():+.1f} v {d.y[~up].mean():+.1f}; luck by shifting {np.mean(r):.2f}; today {q.iloc[-1]:.2f} middle {q.median():.2f}')
