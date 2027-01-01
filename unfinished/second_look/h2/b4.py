from base import *
b=pd.read_csv(D+'benchmarks.csv',parse_dates=['date']).set_index('date'); s=b.nifty500.dropna()
q=s['2021']; p0=s[:'2020'].iloc[-1]; z=pd.concat([pd.Series([p0]),q]); print('2021 deep exact',(z/z.cummax()-1).min()*100)
P=idx().pivot(index='date',columns='key',values='close')
for y in range(2013,2027):
    f=lambda k:(P[k].loc[:f'{y}-12-31'].dropna().iloc[-1]/P[k].loc[:f'{y-1}-12-31'].dropna().iloc[-1]-1)*100
    a,c=f('nifty_smallcap_100'),f('nifty_100'); print(y,round(a,1),round(c,1),'S' if a>c else 'L',end='; ')
print()
def w(s):
    pk=s.cummax(); u=s/pk-1; g=(u==0); d=s.index[g]; d=list(d)+[s.index[-1]]; m=max(((d[i+1]-d[i]).days/30.44,d[i].date(),d[i+1].date()) for i in range(len(d)-1)); return round(m[0],1),m[1:],round(u.min()*100,1)
for k in ['nifty_100','nifty_midcap_150','nifty_smallcap_250']: print(k,w(P[k].dropna()['2016-04-01':]))
# breadth spells
br=pd.read_csv(D+'breadth_history.csv',parse_dates=['date']); t=br[br.universe=='total_market'].set_index('date').above_200
print('med',t.median(),t.quantile([.1,.9]).tolist(),'rec',t['2024-09-26'],'1y',t.loc[:'2026-01-01'].iloc[-1],'1m',t.loc[:'2026-12-01'].iloc[-1])
sp=[];st=None
for i,(d,v) in enumerate(t.items()):
    if st is None and v<40: st=i
    elif st is not None and v>=55: sp.append((t.index[st].date(),i-st)); st=None
print(sp,[n for _,n in sp],np.median([n for _,n in sp]),'open',t.index[st].date() if st is not None else None,len(t)-1-(st or 0)); 
nn=br[br.universe=='total_market'].set_index('date').net_new_highs; print('nnh',nn.iloc[-1],nn.median())
# record day shares
S=sorted(mem_at('2024-09-26')); al={'HEG':'HEGAM','ICICIPRULI':'ICICILIFE'}; a=((LONG[S].ffill().iloc[-1]/LONG.loc['2024-09-26',S]-1)*100).dropna(); print(len(S),len(a),'>=0',(a>=0).mean(),'med',a.median())
bins=[-101,-50,-30,-20,-10,0,10,20,50,100,1e9]; print(pd.cut(a,bins,right=False).value_counts(sort=False).tolist())
# sizes 2026
for k in ['nifty_50','nifty_next_50','nifty_midcap_150','nifty_smallcap_250','nifty_microcap_250','nifty_total_market']:
    S=sorted(mem_at('2025-12-31',k)); a=((LONG[S].loc[:'2026-12-31'].ffill().iloc[-1]/LONG.loc['2025-12-31',S]-1)*100).dropna(); print(k,len(S),round(a.median(),1),'rose',round((a>0).mean()*100,1),'10/90',a.quantile([.1,.9]).round(1).tolist())
S=sorted(mem_at('2025-12-31','nifty_500')-mem_at('2025-12-31','nifty_50')-mem_at('2025-12-31','nifty_next_50')); a=((LONG[S].loc[:'2026-12-31'].ffill().iloc[-1]/LONG.loc['2025-12-31',S]-1)*100).dropna(); print('400',len(S),a.median())
S=sorted(mem_at('2025-12-31','nifty_50')|mem_at('2025-12-31','nifty_next_50')); a=((LONG[S].loc[:'2026-12-31'].ffill().iloc[-1]/LONG.loc['2025-12-31',S]-1)*100).dropna(); print('100',a.median())
# small 12m
S=sorted(mem_at('2026-01-01','nifty_smallcap_250')); a=((LONG[S].ffill().iloc[-1]/LONG.loc['2026-01-01',S]-1)*100).dropna(); print('small 12m',a.median(),(a<0).mean())
S=sorted(mem_at('2026-01-01','nifty_microcap_250')); a=((LONG[S].ffill().iloc[-1]/LONG.loc['2026-01-01',S]-1)*100).dropna(); print('micro 12m',a.median(),(a>0).mean())
# SIP
m=s.resample('ME').last(); m.index=[d for d in m.index]
def sip(n,e): 
    x=m.iloc[e-n+1:e+1] if e+1<=len(m) else None
    return None
for n in (12,36,60,120):
    v=[];L=len(m)
    for e in range(n,L): pay=m.iloc[e-n:e]; v.append(m.iloc[e]/pay.values@np.ones(n)*0 + (m.iloc[e]/pay).sum()/n-1)
    v=np.array(v)*100; print(n,len(v),'now',round(v[-1],1),'med',round(np.median(v),1),'worst',round(v.min(),1),'loss',round((v<0).mean()*100,1),'less than now',round((v<v[-1]).mean()*100,1))
