"""My own account of the written rules. run(**settings) -> dict(line, trades). No code of the site is used."""
import pandas as pd, numpy as np, json, pickle, csv
S='/tmp/claude-0/s/023438141657/scratchpad/'; W=S+'bt_work/'; R=S+'p6b/'
P=pd.read_pickle(W+'P.pkl'); M=np.load(W+'M.npy'); D=P.index; X=P.to_numpy(); C=list(P.columns); n,k=X.shape
F=P.ffill().to_numpy()
sig=pickle.load(open(W+'sig.pkl','rb')); ENDS=sig['ends']; E50=sig['e50']; E200=sig['e200']
SEC=json.load(open(W+'sector.json')); sec=np.array([SEC[c].replace(',','') for c in C])
PRE=json.load(open(W+'sec.json'))['pre']
sec_pre=np.array([PRE.get(c,SEC[c]).replace(',','') for c in C])
PL=json.load(open(W+'pagelab.json'))
SECS={'now':sec,'pre':sec_pre,'page':np.array([PL.get(c,SEC[c]).replace(',','') for c in C])}
LASTI=np.array([np.where(np.isfinite(X[:,j]))[0][-1] if np.isfinite(X[:,j]).any() else -1 for j in range(k)])
HALF=set()
for r in csv.DictReader(open(R+'nse_index_rebuild/pre2010/endings.csv')):
    if r['how'] in ('withdrawn by NSE','suspended','wound up','delisted','open') and not r['holder_got'].strip(): HALF.add(r['company'])
WT=np.array([.1,.3,.3,.2,.1])
LINE={'TATAMTRDVR':'TATAMOTORS','GUJNREDVR':'GUJNRECOKE'}
TM=[c for c in C if c in('TMPV','TATAMOTORS')]
LINE.update({'TATAMTRDVR':'TATA','TMPV':'TATA','TATAMOTORS':'TATA'})
def cost(d,c10=.003,old=True):
    if d>=pd.Timestamp('2010-01-01') or not old: return c10/2
    return .015 if d<pd.Timestamp('2001-01-01') else .006 if d<pd.Timestamp('2004-10-01') else .005
def scores(e,lag,mem,pull=(.0,1.),wt=WT,minobs=63,log=True):
    q=sig['out'][(e,lag)]; sh=q['sh']; z=np.full(sh.shape,np.nan); ok=mem&(q['allc']>=minobs)&np.isfinite(q['px'])
    for j in range(5):
        v=np.where(ok,sh[j],np.nan)
        if np.isfinite(v).sum()<20: continue
        if pull=='sd': m0,s0=np.nanmean(v),np.nanstd(v); v=np.clip(v,m0-3*s0,m0+3*s0)
        else: lo,hi=np.nanquantile(v,pull); v=np.clip(v,lo,hi)
        z[j]=np.clip((v-np.nanmean(v))/np.nanstd(v),-3,3)
    w=wt[:,None]*np.isfinite(z); sc=np.nansum(np.where(np.isfinite(z),z,0)*wt[:,None],0)/np.where(w.sum(0)>0,w.sum(0),np.nan)
    sc[~ok]=np.nan; return sc,q
_h={}; PLACEALL=True; RCAP=None; BUYP=None; SMON=True; UP=True; AVG=True; PS=None
def hole(s):
    if s not in _h:
        a=D.searchsorted(D[s]-pd.DateOffset(years=1),side='right')-1; o=np.zeros(k)
        for j in np.where(np.isfinite(X[s]))[0]:
            ix=a+np.where(np.isfinite(X[a:s+1,j]))[0]; b0=int(LASTC[a,j]); ix=ix if (len(ix) and ix[0]==a) or b0<0 else np.r_[b0,ix]; o[j]=np.diff(D[ix].values.astype('datetime64[D]')).astype(int).max() if len(ix)>1 else 999
        _h[s]=o
    return _h[s]
LASTC=pd.DataFrame(np.where(np.isfinite(X),np.arange(n)[:,None],np.nan)).ffill().fillna(-999).to_numpy()
def run(lock=None,part=False,sigday=True,lab='now',carry=20,lag=1,N=20,keep=90,exit200=True,wt=WT,pull='sd',listday='fill',c10=.003,oldcost=True,start='1999-06-30',seccap=8,log=False,hi_buy=.8,hi_sell=.8,tradeday=True,stop=None,maxgap=None,end=None,both=True,buyrule='min',capacity=.15):
    st=pd.Timestamp(start); cash=100.; sh=np.zeros(k); reset=100.; pend_b={}; pend_s={}; V=np.full(n,np.nan); trades=[]; open_={}; orders={}; waited=[]
    endset={e:None for e in ENDS}; first=ENDS[[D[e] for e in ENDS].index(st)] if st in [D[e] for e in ENDS] else min(e for e in ENDS if D[e]>=st); books={}
    sec=SECS[lab]
    def val(i): return cash+np.nansum(sh*np.where(sh>0,F[i],0))
    lastday=n-1 if end is None else D.searchsorted(pd.Timestamp(end),side='right')-1
    def lim(i,j): return 0 if lock is None else lock[i,j]
    def px(i,j):
        p=F[i,j]
        if LASTI[j]<i-3 and C[j] in HALF and LASTI[j]<n-5 and D[LASTI[j]]<pd.Timestamp('2009-12-15'): return p*.5
        return p
    def sell(i,j,part,why):
        nonlocal cash
        q=sh[j]*part; cash+=q*px(i,j)*(1-cost(D[i],c10,oldcost)); sh[j]-=q
        if part==1:
            sh[j]=0; b=open_.pop(j); trades.append((C[j],b[0],i,px(i,j)/b[1]-1,why,b[2]))
        tl.append((i,j,-q,px(i,j)))
    def buy(i,j,amt,place):
        nonlocal cash
        amt=min(amt,cash); 
        if amt<=1e-9: return
        c=cost(D[i],c10,oldcost); q=amt/(F[i,j]*(1+c)) ; cash-=amt; sh[j]+=q
        if j not in open_: open_[j]=(i,F[i,j],place)
        tl.append((i,j,q,F[i,j]))
    tl=[]
    for i in range(first,lastday+1):
        d=D[i]
        # waiting orders, each day
        if i not in endset or i==lastday:
            for j in list(pend_s):
                if np.isfinite(X[i,j]) and lim(i,j)>=0: sell(i,j,1,pend_s[j][0]); waited.append(('sale',C[j],pend_s[j][1],i)); del pend_s[j]
                elif LASTI[j]<i-20: sell(i,j,1,pend_s[j][0]); del pend_s[j]
            for j in list(pend_b):
                amt,pl,i0,mon=pend_b[j]
                if np.isfinite(X[i,j]) and lim(i,j)<=0 and cash>1e-6 and (cash>=amt*.98 or not pend_s):
                    buy(i,j,amt,pl); 
                    if not mon: waited.append(('purchase',C[j],i0,i))
                    del pend_b[j]
        if i in endset and i<lastday:
            pend_b={}; pend_s={}
            s=i-lag; mem=M[i+1 if i+1<n and D[i+1].day==1 else i] if listday=='first' else M[i] if listday=='fill' else M[s] if listday=='signal' else M[min(i+1,n-1)]
            sc,q=scores(i,lag,mem,pull,wt) if PS is None else PS(i,lag,mem)
            if maxgap and d<pd.Timestamp('2010-01-01'): sc=np.where(hole(s)>maxgap,np.nan,sc)
            p=q['px']; hi=q['hi']
            with np.errstate(invalid='ignore'):
                near=p>=hi_buy*hi; up=p>E50[s]
                passb=np.isfinite(sc)&near&(up|(not UP))
            if tradeday: okb=np.isfinite(X[i])&(np.isfinite(X[s])|(not sigday))
            else: okb=np.ones(k,bool)
            held=np.where(sh>0)[0]; why={}
            stay=[]
            for j in held:
                w=[]
                if not mem[j]: w.append('left')
                elif not np.isfinite(sc[j]):
                    if s-LASTC[s,j]>carry: w.append('silent')
                else:
                    if not p[j]>=hi_sell*hi[j]: w.append('high')
                    if not AVG: pass
                    elif exit200:
                        if p[j]<=E200[s,j] and p[j]<=E50[s,j]: w.append('avg')
                    elif p[j]<=E50[s,j]: w.append('avg')
                if w: why[j]=w
                else: stay.append(j)
            pool=passb.copy(); pool[stay]=True
            sc2=np.where(pool,np.where(np.isfinite(sc),sc,np.where(np.isin(np.arange(k),stay),99,np.nan)),-np.inf); order=np.argsort(-sc2,kind='stable'); order=order[np.isfinite(sc2[order])]
            # one line a company
            seen=set(); o2=[]
            for j in order:
                co=LINE.get(C[j],C[j])
                if co in seen or (co!=C[j] and j not in stay and any(LINE.get(C[x],C[x])==co for x in stay)): continue
                seen.add(co); o2.append(j)
            place={j:a+1 for a,j in enumerate(o2 if not PLACEALL else order)}
            for j in list(stay):
                if place.get(j,999)>keep: why[j]=['place']; stay.remove(j)
            for j in why:    # a second reason, for the count
                if why[j]==['high'] or why[j]==['avg']: pass
            kept=sorted(stay,key=lambda j:place[j]); cnt={}
            K=[]
            for j in kept:
                K.append(j); cnt[sec[j]]=cnt.get(sec[j],0)+1
            new=[]
            cos={LINE.get(C[j],C[j]) for j in K}
            for j in o2:
                if len(K)+len(new)>=N: break
                if j in K or sh[j]>0 or not passb[j] or not okb[j]: continue
                if LINE.get(C[j],C[j]) in cos: continue
                if cnt.get(sec[j],0)>=seccap: continue
                new.append(j); cnt[sec[j]]=cnt.get(sec[j],0)+1
            for j in why:
                if np.isfinite(X[i,j]) and lim(i,j)<0: pend_s[j]=('+'.join(why[j]),i)
                else: sell(i,j,1,'+'.join(why[j]))
            v=val(i); isreset=D[s].month in(3,9) or i==first
            nb=len(K)+len(new); tgt=min(1/max(nb,1),RCAP) if (isreset and RCAP) else (BUYP or 1/N)
            if isreset:
                reset=v; cw={}
                for j in K+new: cw[sec[j]]=cw.get(sec[j],0)+tgt
                TG={j:tgt*(min(1,.4/cw[sec[j]]) if RCAP else 1) for j in K+new}
                for j in K:
                    x=sh[j]*F[i,j]; t=TG[j]*v
                    if x>t and lim(i,j)>=0: q0=(x-t)/F[i,j]; cash+=(x-t)*(1-cost(d,c10,oldcost)); sh[j]-=q0; tl.append((i,j,-q0,F[i,j]))
                for j in K:
                    x=sh[j]*F[i,j]; t=TG[j]*v
                    if x<t and lim(i,j)<=0 and cash>1e-9: buy(i,j,min(t-x,cash),0)
            else:
                for j in K:
                    x=sh[j]*F[i,j]
                    if x>capacity*v and lim(i,j)>=0: q0=(x-capacity*v)/F[i,j]; cash+=(x-capacity*v)*(1-cost(d,c10,oldcost)); sh[j]-=q0; tl.append((i,j,-q0,F[i,j]))
                # a sector over 40%
                w={}
                for j in K: w[sec[j]]=w.get(sec[j],0)+sh[j]*F[i,j]/v
                for a,b in w.items():
                    if b>seccap/N+1e-9:
                        for j in K:
                            if sec[j]==a and lim(i,j)>=0: q0=sh[j]*(1-seccap/N/b); cash+=q0*F[i,j]*(1-cost(d,c10,oldcost)); sh[j]-=q0; tl.append((i,j,-q0,F[i,j]))
            ow=sum(sh[j]*F[i,j] for j in pend_s)*(1-cost(d,c10,oldcost)); m=len(new); res=0.
            for a,j in enumerate(new):
                eq=(cash-res+ow)/max(1,m-a); amt=min((TG[j] if isreset else tgt)*reset,eq) if buyrule=='min' else tgt*reset
                if SMON and not isreset:
                    have=sum(sh[x]*F[i,x] for x in np.where(sh>0)[0] if sec[x]==sec[j] and x not in pend_s)+sum(pend_b[x][0] for x in pend_b if sec[x]==sec[j]); amt=max(min(amt,seccap/N*v-have if RCAP is None or seccap/N<.4 else .4*v-have),0)
                    if amt<=1e-6: continue
                free_=cash-res
                if lim(i,j)>0:
                    pend_b[j]=(amt,place[j],i,False); x=min(amt,free_); res+=x; ow-=amt-x; continue
                if free_+1e-9<amt*(.98 if not part else .02) and pend_s: pend_b[j]=(amt,place[j],i,True); ow-=amt; continue
                buy(i,j,min(amt,free_),place[j])
            orders[i]=(len(why),len(new)); books[i]=[(C[j],sh[j]*F[i,j]/v) for j in np.where(sh>0)[0]]
        V[i]=val(i)
    return dict(V=pd.Series(V[first:lastday+1],D[first:lastday+1]),trades=trades,orders=orders,books=books,waited=waited,open=open_,tl=tl)
def stats(r,a=None):
    v=r['V'] if isinstance(r,dict) else r
    if a is None: v=pd.concat([pd.Series([100.],[v.index[0]-pd.Timedelta(seconds=1)]),v])
    else: v=v.loc[a:]
    y=(v.index[-1]-v.index[0]).days/365.25 if a else (v.index[-1]-v.index[1]).days/365.25
    dd=v/v.cummax()-1; return round(((v.iloc[-1]/v.iloc[0])**(1/y)-1)*100,3),round(dd.min()*100,3),str(dd.idxmin())[:10]
if __name__=='__main__':
    import time
    t=time.time(); r=run(); print('all dealt at once, January',stats(r),'since 2010',stats(r,'2009-12-31'),'before',stats(r['V'].loc[:'2009-12-31']),len(r['trades']),time.time()-t)
    pickle.dump(r,open(W+'r_jan_free.pkl','wb'))
    r=run(keep=40,exit200=False); print('December rules, free',stats(r),stats(r,'2009-12-31'),len(r['trades']))
