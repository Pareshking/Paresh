import numpy as np,pandas as pd,warnings;warnings.filterwarnings('ignore')
S='/tmp/claude-0/s/193589310734/scratchpad/';b=np.load(S+'mc6/base.npz');D=pd.DatetimeIndex(b['dates']);ff=b['ff'];R=np.load(S+'mc6/react.npy');q=np.load(S+'mc6/day0.npz');print(q.files)
at=q['at'];mem=q['mem'];out=[]
hi=pd.DataFrame(ff).rolling(252,min_periods=200).max().to_numpy();m12=np.full(ff.shape,np.nan);m12[252:]=ff[252:]/ff[:-252]-1
for k in range(len(at)-3):
    i=at[k]
    if D[i]<pd.Timestamp('2010-01-01'):continue
    x=np.where(mem[k],R[i],np.nan);ok=np.isfinite(x);p=pd.Series(x).rank(pct=True).to_numpy();
    win=ok&(pd.Series(np.where(mem[k],m12[i],np.nan)).rank(pct=True).to_numpy()>.8)
    for h in(1,3):
        f=ff[at[k+h]]/ff[i]-1;mid=np.nanmean(f[ok])
        for g,u in(('all',ok),('top fifth by 12m',win)):
            y=f-np.nanmean(f[u]);out.append((D[i],h,g,np.nanmean(y[u&(p<=.25)]),np.nanmean(y[u&(p>=.75)])))
o=pd.DataFrame(out,columns=['d','h','g','dis','lik']);o['half']=np.where(o.d<'2018','2010-17','2018-26')
t=o.groupby(['g','h','half'])[['dis','lik']].agg(['mean',lambda x:x.mean()/x.std()*len(x)**.5]);print((t*[100,1,100,1]).round(2))
