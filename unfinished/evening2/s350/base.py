import os,sys,json,warnings; warnings.filterwarnings('ignore')
S='/tmp/claude-0/s/023438141657/scratchpad/'; R=S+'x_s350'; W=S+'n500/s350/'
sys.path.insert(0,R); os.chdir(R)
import logging; logging.disable(50)
import numpy as np,pandas as pd
from src.engine import early_history as eh, index_universe as iu
NEW,OLD=S+'audit2/files_new/',S+'cmp/download/'
EARLY=pd.Timestamp('2010-01-01'); MID=pd.Timestamp('2018-07-01')
def rd(p): d=pd.read_parquet(p); d.index=pd.DatetimeIndex(d.index); return d
def mask(hist,dates,cols):
    """members on each day, under today's ticker"""
    al={k:v['new_symbol'] for k,v in (hist.get('aliases') or {}).items()}
    pos={c:i for i,c in enumerate(cols)}; out=np.zeros((len(dates),len(cols)),bool)
    cur=set(hist['baseline']['symbols']); first=pd.Timestamp(hist['baseline']['date']); ch=[(pd.Timestamp(c['date']),c) for c in hist['changes']]
    k=0; row=None
    for i,d in enumerate(dates):
        if d<first: continue
        moved=row is None
        while k<len(ch) and ch[k][0]<=d: cur=(cur|set(ch[k][1].get('added') or []))-set(ch[k][1].get('removed') or []); k+=1; moved=True
        if moved:
            row=np.zeros(len(cols),bool)
            for s in cur:
                j=pos.get(s); j=pos.get(al.get(s)) if al.get(s) in pos else j
                if j is not None: row[j]=True
        out[i]=row
    return out
class Base:
    def __init__(s,which='new',universe='real',end=None):
        f=W+f'base_{which}.npz'
        early=rd(NEW+'nse_early_close.parquet'); late=rd((NEW if which=='new' else OLD)+'nse_long_close.parquet')
        late=late.loc[:,~late.columns.isin([])]
        px,un=eh.join_close(early,late); px=px[sorted(px)]
        if end: px=px.loc[:end]
        elif which=='old': px=px.loc[:'2026-12-24']
        s.px=px; s.P=px.to_numpy('float64'); s.d=px.index; s.c=list(px.columns); s.which=which
        L=eh.lists(); s.lists=L
        if universe=='real': s.M=mask(eh.join_membership('nifty_500',iu.index_history('nifty_500'),L),s.d,s.c)
        else:
            s.M=mask(iu.index_history('nifty_500'),s.d,s.c)
            v=rd(NEW+'nse_early_value.parquet').drop(columns='ALL'); v=eh.join_value(pd.concat([v,pd.Series(0.,v.index,name='ALL')],axis=1),rd(NEW+'nse_long_value.parquet'),s.c).reindex(s.d)
            o=s.d<EARLY; t=v[o].fillna(0).rolling(21,min_periods=5).mean().to_numpy(); rk=(-t).argsort(1).argsort(1); s.M[o]=(rk<500)&(t>0)
        s.F=pd.DataFrame(s.P).ffill().to_numpy()          # gone companies keep their last price
        s.fresh=pd.DataFrame(s.P).ffill(limit=5).notna().to_numpy()
        b=pd.read_csv(R+'/data/benchmarks.csv',parse_dates=['date']).set_index('date')['nifty500'].dropna(); s.ix0=b
        s.ix=b.reindex(s.d).ffill().to_numpy()
        m=pd.Series(np.arange(len(s.d)),s.d); s.me=m.groupby([s.d.year,s.d.month]).max().to_numpy()
        # twins: an old and a new ticker with the same prices count once
        s.twin=np.zeros(len(s.c),bool)
    def ends(s,a=None,b=None):
        x=s.me
        if s.d[x[-1]].month==s.d[-1].month and s.d[-1]<s.d[-1]+pd.offsets.BMonthEnd(0): x=x[:-1]
        return [i for i in x if (a is None or s.d[i]>=pd.Timestamp(a)) and (b is None or s.d[i]<=pd.Timestamp(b))]
def block(x,f=np.mean,L=6,n=4000,seed=7,lev=95):
    """range of f when blocks of L following months are drawn again"""
    x=np.asarray(x,float); T=len(x); rg=np.random.default_rng(seed); k=int(np.ceil(T/L)); st=rg.integers(0,T,(n,k)); ix=((st[:,:,None]+np.arange(L))%T).reshape(n,-1)[:,:T]
    y=x[ix]; v=np.nanmean(y,1) if f is np.mean else np.array([f(r) for r in y])
    return np.nanpercentile(v,[(100-lev)/2,100-(100-lev)/2]), 2*min(np.mean(v<=0),np.mean(v>0))
def parts(d,x):
    d=pd.DatetimeIndex(d); x=np.asarray(x,float); h=len(x)//2; m=lambda k: float(np.nanmean(x[k])) if np.any(k) else np.nan
    return dict(A=m(d<EARLY),B=m((d>=EARLY)&(d<MID)),C=m(d>=MID),h1=m(np.arange(len(x))<h),h2=m(np.arange(len(x))>=h),since2018=m(d>=pd.Timestamp('2018-01-01')),all=float(np.nanmean(x)),n=len(x))
def show(name,d,x,L=6):
    (lo,hi),p=block(x,L=L); q=parts(d,x); print(f"{name:58s} all {q['all']:+.2f} [{lo:+.2f},{hi:+.2f}] p {p:.3f} | A {q['A']:+.2f} B {q['B']:+.2f} C {q['C']:+.2f} | halves {q['h1']:+.2f} {q['h2']:+.2f} | since 2018 {q['since2018']:+.2f} n {q['n']}")
    return dict(name=name,lo=lo,hi=hi,p=p,**q)
def gap(flag,y,dates,L,n=4000,seed=3,lev=95,f=None):
    """mean of y where flag less mean where not, with its range when blocks of L following rows are drawn again"""
    flag=np.asarray(flag,bool); y=np.asarray(y,float); g=np.isfinite(y); flag,y,d=flag[g],y[g],pd.DatetimeIndex(dates)[g]; T=len(y)
    c=lambda a: np.concatenate([[0],np.cumsum(np.concatenate([a,a[:L]]))]); s1,n1,s0,n0=c(y*flag),c(flag*1.),c(y*~flag),c(~flag*1.)
    rg=np.random.default_rng(seed); st=rg.integers(0,T,(n,max(1,int(round(T/L))))); z=lambda q:(q[st+L]-q[st]).sum(1)
    with np.errstate(all='ignore'): v=z(s1)/z(n1)-z(s0)/z(n0)
    D=lambda k:(y[k&flag].mean()-y[k&~flag].mean()) if (k&flag).any() and (k&~flag).any() else np.nan
    one=np.ones(T,bool); h=np.arange(T)<T//2
    return dict(gap=D(one),on=y[flag].mean(),off=y[~flag].mean(),lo=np.nanpercentile(v,(100-lev)/2),hi=np.nanpercentile(v,100-(100-lev)/2),p=2*min(np.nanmean(v<=0),np.nanmean(v>0)),h1=D(h),h2=D(~h),before2010=D(d<EARLY),since2010=D(d>=EARLY),since2018=D(d>=pd.Timestamp('2018-01-01')),n_on=int(flag.sum()),n=T)
def pg(name,r): print(f"{name:60s} on {r['on']:.2f} off {r['off']:.2f} gap {r['gap']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}] p {r['p']:.3f} halves {r['h1']:+.2f} {r['h2']:+.2f} | <2010 {r['before2010']:+.2f} 2010+ {r['since2010']:+.2f} 2018+ {r['since2018']:+.2f} n {r['n_on']}/{r['n']}"); return dict(name=name,**r)
def spells(flag,quiet):
    """the first day of each spell: on, and not on in the `quiet` rows before"""
    flag=np.asarray(flag,bool); last=-10**9; o=[]
    for i in np.nonzero(flag)[0]:
        if i-last>quiet: o.append(i)
        last=i
    return o
