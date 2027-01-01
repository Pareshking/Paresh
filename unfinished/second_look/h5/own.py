# my own run of the rule from its words, from the raw closes
import pandas as pd, numpy as np, json, sys
F='files/';D='site/data/'
def load():
    L=pd.read_parquet(F+'nse_long_close.parquet'); E=pd.read_parquet(F+'nse_early_close.parquet')
    E=E[E.index<'2010-01-01']; L=L[L.index>='2010-01-01']
    # level joint: scale early file to long file on last common session
    L0=pd.read_parquet(F+'nse_long_close.parquet'); d=E.index[-1]
    k=(L0.loc[:d].ffill(limit=10).iloc[-1]/E.ffill(limit=10).iloc[-1]).reindex(E.columns)
    E=E*k.where((k>0),1.0)
    X=pd.concat([E,L]); return X[X.index<='2026-12-31']
def members():
    e=json.load(open(D+'reference/early_lists.json'))['indices']['nifty_500']; m=json.load(open(D+'membership_history.json'))['indices']['nifty_500']
    out=[]
    for q,hi in((e,'2010-01-01'),(m,'2099')):
        s=set(q['baseline']['symbols']); out.append((q['baseline']['date'],set(s)))
        for c in sorted(q['changes'],key=lambda c:c['date']):
            if c['date']>=hi: break
            s=(s-set(c['removed']))|set(c['added']); out.append((c['date'],set(s)))
    return sorted(out,key=lambda x:x[0])
X=load(); M=members(); dates=X.index
P=X.ffill(limit=20); R=np.log(P).diff()
E50=P.ewm(span=50,adjust=False,min_periods=50).mean(); E200=P.ewm(span=200,adjust=False,min_periods=200).mean(); H=P.rolling(252,min_periods=126).max()
W={1:.1,3:.3,6:.3,9:.2,12:.1}
def mem(d):
    d=str(d.date()); r=None
    for a,s in M:
        if a<=d: r=s
        else: break
    return r
def score(t,W=W):
    u=[c for c in mem(dates[t]) if c in P.columns and P[c].iat[t]>0]
    n=P[u].iloc[max(0,t-63):t+1].notna().sum(); u=[c for c in u if n[c]>=63]
    S=0;Wt=0
    for m,w in W.items():
        a=dates.searchsorted(dates[t]-pd.DateOffset(months=m),side='right')-1
        if a<0: continue
        r=np.log(P[u].iloc[t]/P[u].iloc[a]); sd=R[u].iloc[a+1:t+1].std()*np.sqrt(t-a); z=r/sd
        z=z.replace([np.inf,-np.inf],np.nan); lo,hi=z.quantile(.01),z.quantile(.99); q=z.clip(lo,hi); q=((z-q.mean())/q.std()).clip(-3,3)
        S=S+q.fillna(0)*w; Wt=Wt+q.notna()*w
    return (S/Wt).dropna().sort_values(ascending=False)
ends=[i for i in range(len(dates)) if i+1<len(dates) and dates[i].month!=dates[i+1].month]; 
def cost(d): return .003 if d>=pd.Timestamp('2010-01-01') else (.01 if d>=pd.Timestamp('2004-10-01') else .02)
lk=pd.read_parquet(F+'own_test_tables.parquet'); lk=lk[lk.kind=='lock']; LOCK=dict(zip(zip(lk.symbol,pd.to_datetime(lk.date)),lk.value))
SEC=json.load(open(D+'reference/early_lists.json'))['sectors']; 
SC={}
def scr(t,W): 
    k=(t,tuple(W.items())); 
    if k not in SC: SC[k]=score(t,W)
    return SC[k]
def run(start='1999-06-30',N=20,exitp=90,hb=.20,hs=.20,W=W,buyema=50,sell2=True,both=True,locks=True,log=False):
    st=dates.searchsorted(pd.Timestamp(start),side='right')-1; hold={}; cash=1.0; V=[];trades=0; pend_s=set(); 
    i0=ends.index(st) if st in ends else None
    px=P.values; col={c:i for i,c in enumerate(P.columns)}
    px=P.ffill().values
    lastt=None; picks={}
    todo_buy=[]
    for t in range(st,len(dates)):
        d=dates[t]
        if lastt is not None:
            for c in hold: 
                a=px[t-1,col[c]]; z=px[t,col[c]]
                if z>0 and a>0: hold[c]*=z/a
        def islock(c,side): 
            v=LOCK.get((c,d)); return locks and v is not None and ((v>0 and side=='b') or (v<0 and side=='s'))
        if t in ends:
            s=t-1; sc=scr(s,W); pr=P.iloc[s]; e5=(E50 if buyema==50 else E200).iloc[s]; e2=E200.iloc[s]; e50=E50.iloc[s]; hi=H.iloc[s]
            ok=[c for c in sc.index if pr[c]>e5[c] and pr[c]>=(1-hb)*hi[c]]
            okset=set(ok)|set(hold); order=[c for c in sc.index if c in okset]; place={c:i+1 for i,c in enumerate(order)}
            m=mem(d); out=set()
            for c in hold:
                if c not in m or c not in place or place[c]>exitp or pr[c]<(1-hs)*hi[c] or (pr[c]<e2[c] and (pr[c]<e50[c] or not both)): out.add(c)
            pend_s=out; todo_buy=[c for c in ok[:N*3] if place[c]<=N and c not in hold]; 
            fresh=True
        # sales
        cs=cost(d)/2
        for c in list(pend_s):
            if c in hold and not islock(c,'s'): cash+=hold.pop(c)*(1-cs); pend_s.discard(c); trades+=1
        if t in ends:
            free=N-len(hold); 
            tot=cash+sum(hold.values()); buys=todo_buy[:max(0,free)]; 
            if d.month in(3,9) :
                tgt=tot/N
                for c in hold:
                    if c in pend_s: continue
                    dv=tgt-hold[c]; cash-=dv+abs(dv)*cs; hold[c]=tgt
            if buys:
                part=min(tot/N,max(cash,0)/max(free,1)) if len(buys)<free else min(tot/N*1.0,max(cash,0)/len(buys))
                for c in buys:
                    if islock(c,'b'): continue
                    cash-=part; hold[c]=part*(1-cs); trades+=1
            picks[str(d.date())]=list(hold)
        V.append((d,cash+sum(hold.values()))); lastt=t
    V=pd.Series(dict(V)); return V,trades,picks
def stat(V):
    n=(V.index[-1]-V.index[0]).days/365.25; dd=(V/V.cummax()-1)
    return round(((V.iloc[-1]/V.iloc[0])**(1/n)-1)*100,2),round(dd.min()*100,1),str(dd.idxmin().date())
if __name__=='__main__':
    b=json.load(open(D+'backtest_page.json')); codes=b['codes']
    for st in('1999-06-30','2009-12-31'):
        for lo in(True,False):
            V,tr,pk=run(st,locks=lo); print(st,'locks',lo,stat(V),'trades',tr)
            if lo and st[:4]=='1999':
                ye=V.groupby(V.index.year).last(); y=(ye/ye.shift().fillna(V.iloc[0])-1)*100
                for r in b['years']: print(r[0],r[2],round(y[r[0]],1))
                ov=[]
                for l in b['lists']: 
                    a={codes[i] for i,_ in l[2]}; q=set(pk.get(l[0],[])); 
                    if q: ov.append(len(a&q)/max(1,len(a)))
                print('overlap of lists',np.mean(ov),np.mean(ov[-60:]))
                print('last list',pk.get('2026-11-30'),[codes[i] for i,_ in b['lists'][-1][2]])
    V,tr,pk=run('1999-06-30',exitp=40,hs=9,both=False); print('roughly old',stat(V))
