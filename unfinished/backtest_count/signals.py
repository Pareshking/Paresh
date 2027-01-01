"""My own scores, filters and averages on every month's second-last close."""
import pandas as pd, numpy as np, json
S='/tmp/claude-0/s/023438141657/scratchpad/'; W=S+'bt_work/'
P=pd.read_pickle(W+'P.pkl'); M=np.load(W+'M.npy'); D=P.index; X=P.to_numpy()
lx=np.log(X)
# each real close's change since the last real close, if that is at most 5 sessions back
n,k=X.shape; prev=np.full(k,np.nan); pi=np.full(k,-999); r=np.full((n,k),np.nan); gap=np.zeros((n,k),int)
for i in range(n):
    ok=np.isfinite(X[i]); g=i-pi
    use=ok&(g<=5)&np.isfinite(prev); r[i,use]=np.log(X[i,use]/prev[use])
    gap[i]=g; prev[ok]=X[i,ok]; pi[ok]=i
last=pd.DataFrame(X).ffill(limit=20).to_numpy()
e50=P.ewm(span=50,min_periods=30).mean().to_numpy(); e200=P.ewm(span=200,min_periods=30).mean().to_numpy()
ym=D.year*12+D.month; ends=[np.where(ym==m)[0][-1] for m in sorted(set(ym))]; 
ends=[e for e in ends if D[e]>=pd.Timestamp('1999-06-01')]
if D[ends[-1]]<pd.Timestamp('2026-12-31'): print('last',D[ends[-1]])
out={}
for e in ends:
    for lag in (1,0):
        s=e-lag; t=D[s]; z={}
        row={'score':[], 'n':None}
        sh=np.full((5,k),np.nan)
        for j,mo in enumerate((1,3,6,9,12)):
            a=D.searchsorted(t-pd.DateOffset(months=mo),side='right')-1
            if a<0: continue
            st=last[a] if False else X[a]
            # the last real close on or before that day, at most 5 sessions old
            st=np.where(np.isfinite(X[a]),X[a],np.nan)
            for b in range(1,21):
                st=np.where(np.isfinite(st),st,X[a-b] if a-b>=0 else np.nan)
            w=r[a+1:s+1]; c=np.isfinite(w).sum(0); sd=np.nanstd(np.where(c>0,w,0),0)
            with np.errstate(all='ignore'): sh[j]=np.log(last[s]/st)/(sd*np.sqrt(c))
            sh[j][~np.isfinite(sh[j])|(c<10)]=np.nan
        a=D.searchsorted(t-pd.DateOffset(years=1),side='right')-1
        w=X[a:s+1]; cnt=np.isfinite(w).sum(0); hi=np.nanmax(np.where(np.isfinite(w),w,-1),0); hi[cnt<126]=np.nan
        allc=np.isfinite(X[:s+1]).sum(0)
        # longest hole in the year, calendar days
        out[(e,lag)]=dict(px=last[s],sh=sh,hi=hi,cnt=cnt,allc=allc)
import pickle; pickle.dump(dict(out=out,ends=ends,e50=e50,e200=e200,gap=gap),open(W+'sig.pkl','wb'))
print(len(ends),D[ends[0]],D[ends[-1]])
