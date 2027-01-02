from base import *
def xsec(b,tag):
    me=b.ends('1998-08-01'); P,F,M=b.P,b.F,b.M; lr=np.diff(np.log(np.where(b.fresh,F,np.nan)),axis=0,prepend=np.nan); vol=pd.DataFrame(lr).rolling(252,min_periods=200).std().to_numpy()*252**.5
    out={k:[] for k in ('calm','los1','los1avg','los3','los3avg','dates','low1','low3')}
    for i,j in zip(me[:-1],me[1:]):
        who=M[i]&b.fresh[i]; r=np.where(who,F[j]/F[i]-1,np.nan)*100; avg=np.nanmean(r)
        def fifth(x):
            ok=who&np.isfinite(x)&np.isfinite(r); 
            if ok.sum()<100: return np.nan,np.nan
            q=np.argsort(x[ok],kind='stable'); k=ok.sum()//5; y=r[ok][q]; return y[:k].mean(),y[-k:].mean()
        lo,hi=fifth(vol[i]); out['calm'].append(lo-hi)
        x=F[i]/F[max(i-21,0)]-1 if i>=21 else np.full(len(r),np.nan); lo,hi=fifth(np.where(np.isfinite(P[max(i-21,0)])|b.fresh[max(i-21,0)],x,np.nan)); out['los1'].append(lo-hi); out['los1avg'].append(lo-avg)
        if i>=756: x=np.where(b.fresh[i-756],F[i]/F[i-756]-1,np.nan); lo,hi=fifth(x)
        else: lo=hi=np.nan
        out['los3'].append(lo-hi); out['los3avg'].append(lo-avg); out['dates'].append(b.d[i])
    d=np.array(out['dates']); res=[]
    for k in ('calm','los1','los1avg','los3','los3avg'):
        x=np.array(out[k]); g=np.isfinite(x); res.append(show(tag+' '+k,d[g],x[g]))
    return res,out
if __name__=='__main__':
    for v,u in (('old','traded'),('new','traded'),('new','real')): 
        b=Base(v,u); xsec(b,f'{v}/{u}')
