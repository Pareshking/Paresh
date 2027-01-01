import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
import itertools
d=json.load(open(R+'data/backtest_page.json')); codes=d['codes']
B=[(C.index(codes[b[0]]),b[14],b[4]) for b in d['buys']]; S2={str(D[e-1].date()):e for e in ENDS}
by={}
for j,sg,p in B: by.setdefault(S2[sg],[]).append((j,p))
E_=sorted(by)[::4]
r=np.full((n,k),np.nan); prev=np.full(k,np.nan); pi=np.full(k,-999)
for i in range(n):
    ok=np.isfinite(X[i]); use=ok&(i-pi<=5)&np.isfinite(prev); r[i,use]=X[i,use]/prev[use]-1; prev[ok]=X[i,ok]; pi[ok]=i
lr=np.log1p(r)
FF=pd.DataFrame(X).ffill(limit=5).to_numpy()
def sh_(e,kind,num,cn):
    s=e-1; t=D[s]; o=np.full((5,k),np.nan); R_=lr if kind=='log' else r
    for a,mo in enumerate((1,3,6,9,12)):
        q=D.searchsorted(t-pd.DateOffset(months=mo),side='right')-1; w=R_[q+1:s+1]; c=np.isfinite(w).sum(0); sd=np.nanstd(w,0)
        g=X[s]/FF[q]; x=np.log(g) if num=='log' else g-1
        with np.errstate(all='ignore'): v=x/(sd*np.sqrt(c if cn=='c' else s-q)); v[~np.isfinite(v)|(c<10)]=np.nan; o[a]=v
    return o
def zs(v,mode):
    m,sd=np.nanmean(v),np.nanstd(v)
    if mode=='none': return (v-m)/sd
    if mode=='clip': return np.clip((v-m)/sd,-3,3)
    if mode=='w3': w=np.clip(v,m-3*sd,m+3*sd); return (w-np.nanmean(w))/np.nanstd(w)
    if mode=='w3c': w=np.clip(v,m-3*sd,m+3*sd); return np.clip((w-np.nanmean(w))/np.nanstd(w),-3,3)
    if mode=='mad': md=np.nanmedian(v); q=1.4826*np.nanmedian(abs(v-md)); w=np.clip(v,md-3*q,md+3*q); return np.clip((w-np.nanmean(w))/np.nanstd(w),-3,3)
    if mode=='half%': lo,hi=np.nanquantile(v,(.005,.995)); w=np.clip(v,lo,hi); return np.clip((w-np.nanmean(w))/np.nanstd(w),-3,3)
import warnings; warnings.filterwarnings('ignore')
for kind,num,cn in [('simple','log','c'),('log','log','c'),('log','log','s'),('simple','log','s')]:
    sh={e:sh_(e,kind,num,cn) for e in E_}
    for mode in('none','clip','w3','w3c','mad','half%'):
        df=[]
        for e in E_:
            s=e-1; m=M[e]; q=sig['out'][(e,1)]; ok=m&(q['allc']>=63)&np.isfinite(X[s])
            if D[e]<pd.Timestamp('2010-01-01'): ok&=~(hole(s)>30)
            z=np.array([zs(np.where(ok,x,np.nan),mode) for x in sh[e]]); w=WT[:,None]*np.isfinite(z); sc=np.nansum(z*WT[:,None],0)/w.sum(0); sc[~ok]=np.nan
            v=np.where(np.isfinite(sc)&(X[s]>=.8*q['hi'])&(X[s]>E50[s]),sc,-9)
            for j,p in by[e]: df.append((v>v[j]).sum()+1-p if v[j]>-9 else 999)
        df=np.array(df); print(kind,num,cn,mode,round((df==0).mean(),3),round((abs(df)<=1).mean(),3),(df>900).sum(),len(df))
