from base import *
def run(b,tag):
    ema=b.px.ewm(span=200,min_periods=200).mean().to_numpy(); P,F,M=b.P,b.F,b.M; n=len(P); H=126
    ab=np.where(np.isfinite(P)&np.isfinite(ema),P>ema,np.nan); ab=pd.DataFrame(ab).ffill(limit=5).to_numpy()
    below=pd.DataFrame((ab==0).astype(float)).rolling(126).sum().shift(1).to_numpy()
    ev=(ab==1)&(below>=126)&M&np.isfinite(P); i,j=np.nonzero(ev); k=(i+H<n)&np.isfinite(b.ix[i]); i,j=i[k],j[k]
    r=F[i+H,j]/F[i,j]-1; ixr=b.ix[i+H]/b.ix[i]-1
    days=np.unique(i); avg={d:(np.nanmean((F[d+H]/F[d]-1)[M[d]&b.fresh[d]]),np.mean((F[d+H]/F[d]-1)[M[d]&b.fresh[d]]>b.ix[d+H]/b.ix[d]-1)) for d in days}; av=np.array([avg[d][0] for d in i]); hb=np.array([avg[d][1] for d in i])
    x=(r-av)*100; d=b.d[i]; m=pd.DataFrame({'m':d.to_period('M'),'x':x,'hit':(r>ixr)*100.,'any':hb*100}); q=lambda k:(round(x[k].mean(),1),int(k.sum()),round(m.hit[k].mean()),round(m['any'][k].mean()))
    print(tag,'cases',len(x),'less the average share %.1f; beat the index %.0f, any share on those days %.0f'%(x.mean(),m.hit.mean(),m['any'].mean()),'A',q(np.asarray(d<EARLY)),'B',q(np.asarray((d>=EARLY)&(d<MID))),'C',q(np.asarray(d>=MID)),'since 2018',q(np.asarray(d>=pd.Timestamp('2018'))))
    g=m.groupby('m').x.agg(['sum','size']); g=g.reindex(pd.period_range(g.index[0],g.index[-1],freq='M'),fill_value=0); a,c=g['sum'].to_numpy(),g['size'].to_numpy(float); rg=np.random.default_rng(5); L=12; T=len(a); ix=((rg.integers(0,T,(4000,T//L+1))[:,:,None]+np.arange(L))%T).reshape(4000,-1)[:,:T]; w=a[ix].sum(1)/c[ix].sum(1); h=len(a)//2; print('    range',np.percentile(w,[2.5,97.5]).round(1),'p',2*min((w<=0).mean(),(w>0).mean()),'halves %.1f %.1f'%(a[:h].sum()/c[:h].sum(),a[h:].sum()/c[h:].sum()))
    # against shares still below the line on the same day
    bl={}; 
    for dd_ in days:
        kk=M[dd_]&b.fresh[dd_]&(ab[dd_]==0); bl[dd_]=np.nanmean((F[dd_+H]/F[dd_]-1)[kk]) if kk.sum()>5 else np.nan
    y=(r-np.array([bl[t] for t in i]))*100; print('    less shares still below the line %.1f'%np.nanmean(y))
if __name__=='__main__':
    for v,u in (('old','traded'),('new','traded'),('new','real')): run(Base(v,u),f'{v}/{u}')
