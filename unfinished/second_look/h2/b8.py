from base import *
P=idx().pivot(index='date',columns='key',values='close')
def falls(s):
    pk=s.cummax(); u=s/pk-1; lo=u.idxmin(); top=s[:lo].idxmax(); aft=s[lo:]; bk=aft[aft>=s[top]]; 
    d=list(s.index[u==0])+[s.index[-1]]; m=max(((d[i+1]-d[i]).days/30.44,d[i].date(),d[i+1].date()) for i in range(len(d)-1))
    return round(u.min()*100,1),top.date(),lo.date(),bk.index[0].date() if len(bk) else None,round(m[0],1),m[1],m[2],'now',round(u.iloc[-1]*100,1)
for k in ['nifty_500','nifty_psu_bank','nifty_media','nifty_metal','nifty_auto','nifty_realty','nifty_pharma','nifty_bank','nifty_it','nifty_financial_services','nifty_energy','nifty_fmcg','nifty_private_bank','nifty_oil_gas','nifty_consumer_durables','nifty_healthcare_index']: print(k,falls(P[k].dropna()))
# IT alone
s=P.nifty_it; t=s[:'2026-07-01'].idxmax(); print('IT',t.date(),(s['2026-07-01']/s[t]-1)*100,(P.nifty_500['2026-07-01']/P.nifty_500[t]-1)*100, s['2026'].idxmin())
# 10% falls of nifty 500 since 2012
s=P.nifty_500.dropna(); 
def phases(s,th=.10):
    out=[];mode='up';pk=s.iloc[0];pd_=s.index[0]
    hi=pd_;lo=None
    for d,v in s.items():
        if mode=='up':
            if v>=s[hi]: hi=d
            elif v<=s[hi]*(1-th): mode='dn';lo=d
        else:
            if v<s[lo]: lo=d
            elif v>=s[hi] : out.append((hi,lo));mode='up';hi=d
    if mode=='dn': out.append((hi,lo))
    return out
f=phases(s); print('falls to new high rule',len(f),[(a.date(),b.date(),round((s[b]/s[a]-1)*100)) for a,b in f])
def phases2(s,th=.10):
    out=[];mode='up';hi=s.index[0];lo=None
    for d,v in s.items():
        if mode=='up':
            if v>=s[hi]: hi=d
            elif v<=s[hi]*(1-th): mode='dn';lo=d
        else:
            if v<s[lo]: lo=d
            elif v>=s[lo]*(1+th): out.append((hi,lo));mode='up';hi=d
    if mode=='dn': out.append((hi,lo))
    return out
f=phases2(s); print('10% up/down',len(f),[(a.date(),b.date()) for a,b in f])
for k in ['nifty_pharma','nifty_it','nifty_fmcg','nifty_metal','nifty_auto','nifty_realty']:
    q=P[k]; less=[(q[b]/q[a])>(s[b]/s[a]) for a,b in f]; up=[(q[f[i+1][0]]/q[f[i][1]])>(s[f[i+1][0]]/s[f[i][1]]) for i in range(len(f)-1)]; print(k,sum(less),len(less),sum(up),len(up))
# ten-month rule
b=pd.read_csv(D+'benchmarks.csv',parse_dates=['date']).set_index('date').nifty500.dropna(); m=b.resample('ME').last()[:'2026-12-31']; av=m.rolling(10).mean(); ab=(m>av)[av.notna()]; print(ab.index[0].date(),len(ab),ab.mean()); r=m.pct_change().shift(-1)[ab.index]; r=r.dropna(); ru=(1+r.where(ab[r.index],0)).cumprod(); st=(1+r).cumprod(); print('stay',st.iloc[-1],'rule',ru.iloc[-1],'dd',(ru/ru.cummax()-1).min(),(st/st.cummax()-1).min()); 
for a,z in (('2000','2012-12-31'),('2013','2026')): q=r[a:z]; print(a,q[ab[q.index]].mean()*100,q[~ab[q.index]].mean()*100)
# left 750
for k in MH['indices']: print(k,MH['indices'][k]['baseline']['date'],end='; ')
S0=mem_at('2026-01-01'); S1=set(pd.read_parquet(F+'rankings.parquet').Symbol); al={'HEG':'HEGAM','ICICIPRULI':'ICICILIFE'}; S0b={al.get(x,x) for x in S0}; left=S0b-S1; print('\nleft',len(left)); inv={v:k for k,v in al.items()}
g=lambda S:((LONG[[x for x in S if x in LONG]].ffill().iloc[-1]/LONG.loc['2026-01-01',[x for x in S if x in LONG]]-1)*100)
a=g(left); print(a.median(),(a<0).sum(),a.notna().sum(), 'stay',g(S0b&S1).median(), len(S0b&S1))
