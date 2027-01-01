"""My own count of a month of every record. No code of the site is imported: written rules, dated lists, closes. mine.py <git ref> [nse]"""
import sys, json, io, subprocess, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
S='/tmp/claude-0/s/023438141657/scratchpad/'; REPO='/home/user/paresh'; T=pd.Timestamp
def git(ref,p): return subprocess.check_output(['git','-C',REPO,'show',f'{ref}:{p}'])
def closes(kind='screener',store=S+'rel/screener_prices.parquet',long=S+'rel/nse_long_close.parquet'):
    L=pd.read_parquet(long).loc['2025-06-01':].astype(float)
    if kind=='nse': return L
    d=pd.read_parquet(store); d=d.xs('Close',axis=1,level=1).loc['2025-06-01':].astype(float); d=d.dropna(how='all')
    return d.reindex(columns=d.columns.union(L.columns)).combine_first(L[[c for c in L if c not in d or d[c].isna().all()]])
class Lists:
    def __init__(s,ref):
        s.h=json.loads(git(ref,'data/membership_history.json')); s.n=json.loads(git(ref,'data/nanocap_membership.json'))['months']
        s.al={a:b['new_symbol'] for a,b in s.h['aliases'].items()}
    def idx(s,key,d):
        t=s.h['indices'][key]; b=t['baseline']
        if T(b['date'])>d: return set(b['symbols'])
        m=set(b['symbols'])
        for c in t['changes']:
            if T(c['date'])<=d: m|=set(c['added']); m-=set(c['removed'])
        return {s.al.get(x,x) for x in m}
    def nano(s,d,old=False):
        k=max(a for a,v in s.n.items() if T(a)<=d and not (old and v.get('rule'))); return set(s.n[k]['symbols'])
    def of(s,sys_,d):
        a=s.idx('nifty_total_market',d)
        return {'1000':lambda:s.idx('nifty_1000',d),'nano':lambda:s.nano(d),'combined':lambda:a|s.nano(d,True)}.get(sys_,lambda:a)()
def labels(ref):
    o={}
    tv=pd.read_csv(io.BytesIO(git(ref,'data/nse_tv_classification.csv'))); 
    sec=pd.read_csv(io.BytesIO(git(ref,'data/reference/nse_classification.csv'))); nse=dict(zip(sec.Symbol,sec.Sector))
    idx={}
    for f in ('ind_niftytotalmarket_list','ind_nifty1000_list'):
        q=pd.read_csv(io.BytesIO(git(ref,f'data/indices/{f}.csv'))); idx[f]=dict(zip(q['Symbol'],q['Industry']))
    a={**idx['ind_nifty1000_list'],**idx['ind_niftytotalmarket_list']}
    votes=pd.DataFrame({'t':tv.set_index('Symbol').TV_Industry,'i':pd.Series(a)}).dropna().groupby('t')['i'].agg(lambda x:x.value_counts().index[0]).to_dict()
    def lab(s,nano_nse=False):
        if nano_nse and isinstance(nse.get(s),str): return nse[s]
        if s in a: return a[s]
        return votes.get(tv.set_index('Symbol').TV_Industry.to_dict().get(s),nse.get(s,'own '+s))
    tvd=tv.set_index('Symbol').TV_Industry.to_dict()
    def lab2(s,nano_nse=False):
        if nano_nse and isinstance(nse.get(s),str): return nse[s]
        return a[s] if s in a else votes.get(tvd.get(s),nse.get(s,'own '+s))
    return lab2
WT={'live':(.1,.3,.3,.2,.1),'long':(0,.1,.2,.3,.4)}
def table(P,s,mem,wt='live',skip=0,onbefore=True):
    """score, close, year high, averages of every member on session s, `skip`: the score's own day so many sessions earlier"""
    D=P.index; i=D.get_loc(s); cols=[c for c in P if c in mem]; X=P[cols]; F=X.ffill(limit=5); z=[]
    k=i-skip; t=D[k]
    for mo in (1,3,6,9,12):
        b=t-pd.DateOffset(months=mo); a=D.searchsorted(b,side='right')-1 if onbefore else D.searchsorted(b,side='left')
        w=X.iloc[a:k+1]; lx=np.log(w.ffill(limit=5)); r=lx.diff().where(w.notna()); n=r.notna().sum()
        sh=(lx.iloc[-1]-lx.iloc[0])/(r.std(ddof=0)*np.sqrt(n)); sh[(n<10)|~np.isfinite(sh)]=np.nan
        m,d=sh.mean(),sh.std(ddof=0); v=sh.clip(m-3*d,m+3*d); z.append(((v-v.mean())/v.std(ddof=0)).clip(-3,3))
    Z=pd.concat(z,axis=1).to_numpy(); w=np.array(WT[wt])*np.isfinite(Z); sc=np.nansum(np.where(np.isfinite(Z),Z,0)*w,1)/np.where(w.sum(1)>0,w.sum(1),np.nan)
    yr=X.loc[s-pd.DateOffset(days=365):s]; q=pd.DataFrame({'score':sc,'px':F.iloc[i],'hi':yr.max().where(yr.notna().sum()>=126)},index=cols)
    q.loc[X.iloc[:i+1].notna().sum()<63,'score']=np.nan; q.loc[q.px.isna(),'score']=np.nan
    for n in (50,200): q[f'e{n}']=X.iloc[:i+1].ewm(span=n,min_periods=30).mean().iloc[-1]
    return q
RULE={'750':{}, 'nano':{}, 'combined':{}, '1000':{}, 'recommendation':dict(N=30,keep=90,ema=200), 'high90':dict(near=.9), 'breadth_long':dict(near=.9,wt='long'), 'skip5':dict(skip=5),
      'loose_exit':dict(keep=90,exit=200), 'loose_exit_skip5':dict(keep=90,exit=200,skip=5)}
def choose(q,held,lab,N=20,keep=40,ema=50,exit=None,near=.8,**_):
    exit=exit or ema
    ok=q.score.notna()&(q.px>=near*q.hi)&(q.px>q[f'e{ema}'])
    # a holding stays by its own average; its high and place as for buying
    st=[h for h in held if h in q.index and np.isfinite(q.score[h]) and q.px[h]>=near*q.hi[h] and (q.px[h]>q[f'e{exit}'][h])]
    pool=q[ok|q.index.isin(st)].sort_values('score',ascending=False); place={c:n+1 for n,c in enumerate(pool.index)}
    kept=[h for h in st if place[h]<=keep]; cnt={}; cap=int(round(.4*N))
    for h in kept: cnt[lab(h)]=cnt.get(lab(h),0)+1
    new=[]
    for c in pool.index:
        if len(kept)+len(new)>=N: break
        if c in kept or not ok[c] or c in held and c in kept: continue
        if cnt.get(lab(c),0)>=cap: continue
        new.append(c); cnt[lab(c)]=cnt.get(lab(c),0)+1
    return kept,new,place
def renames(ref):
    o={}
    for l in git(ref,'data/reference/nse/symbolchange.csv').decode('latin1').splitlines():
        r=[x.strip() for x in l.split(',')]
        if len(r)>=4:
            try: d=pd.to_datetime(r[-1],format='mixed',dayfirst=True)
            except Exception: continue
            if d>=T('2026-09-01'): o[r[-3]]=r[-2]
    return o
def joined(P,ren):
    P=P.copy()
    for a,b in ren.items():
        if a in P and b in P: P[b]=P[b].combine_first(P[a]); P=P.drop(columns=a)
        elif a in P: P=P.rename(columns={a:b})
    return P
C=.0015
class Account:
    """Shares and cash. A trade costs 0.15% of its value."""
    def __init__(s,P): s.P=P; s.F=P.ffill(); s.sh={}; s.cash=1.; s.reset=1.; s.v={}
    def val(s,d): return s.cash+sum(q*s.F.at[d,c] for c,q in s.sh.items())
    def equal(s,d,names,w):
        v=s.val(d); old={c:q*s.F.at[d,c] for c,q in s.sh.items()}; tgt={c:w*v for c in names}
        cost=C*sum(abs(tgt.get(c,0)-old.get(c,0)) for c in {*old,*tgt}); k=(v-cost)/v
        s.sh={c:a*k/s.F.at[d,c] for c,a in tgt.items()}; s.cash=(v-sum(tgt.values()))*k; s.reset=s.val(d); return cost/v
    def drift(s,d,kept,new,N,lab,cap=.15,room=.4):
        v0=s.val(d); cost=0; px=s.F.loc[d]
        def trim(c,to):
            nonlocal cost
            x=s.sh[c]*px[c]-to
            if x>1e-12: s.sh[c]-=x/px[c]; s.cash+=x*(1-C); cost+=x*C
        for c in list(s.sh):
            if c not in kept: a=s.sh.pop(c)*px[c]; s.cash+=a*(1-C); cost+=a*C
        for c in kept: trim(c,cap*v0)
        w={}
        for c in kept: w[lab(c)]=w.get(lab(c),0)+s.sh[c]*px[c]/v0
        s.over={g:round(x*100,1) for g,x in w.items() if x>room+1e-9}
        for c in kept:
            if w[lab(c)]>room+1e-9: trim(c,s.sh[c]*px[c]*room/w[lab(c)])
        have={}
        for c in kept: have[lab(c)]=have.get(lab(c),0)+s.sh[c]*px[c]
        for n,c in enumerate(new):
            a=max(0,min(s.reset/N,s.cash/(1+C)/(len(new)-n),room*v0-have.get(lab(c),0))); s.sh[c]=a/px[c]; s.cash-=a*(1+C); cost+=a*C; have[lab(c)]=have.get(lab(c),0)+a
        return cost/v0
    def mark(s,a,b):
        for d in s.P.loc[a:b].index: s.v[d]=s.val(d)
    def weights(s,d): v=s.val(d); return {c:q*s.F.at[d,c]/v for c,q in s.sh.items()}
