from base import *
a=idx(); P=a.pivot(index='date',columns='key',values='close'); E=a.pivot(index='date',columns='key',values='pe')
ks=['nifty_50','nifty_500','nifty_total_market','nifty_midcap_150','nifty_smallcap_250','nifty_microcap_250','nifty_next_50','nifty_bank']
for k in ks:
    e=E[k].dropna(); e2=e['2021-04-01':]; n=e.iloc[-1]
    eps=(P[k]/E[k]).dropna()
    f=lambda d: eps.loc[:d].iloc[-1]
    print(k,'pe',n,'med',round(e2.median(),2),'10-90',e2.quantile(.1).round(2),e2.quantile(.9).round(2),'place',round((e2<n).mean()*100,1),'1Dec pl',round((e2<e.loc[:'2026-12-01'].iloc[-1]).mean()*100,1),'1Oct',round((e2<e.loc[:'2026-10-01'].iloc[-1]).mean()*100,1),'1Dec',e.loc[:'2026-12-01'].iloc[-1],'yr',e.loc[:'2026-01-01'].iloc[-1],'rec',e.loc[:'2024-09-26'].iloc[-1],
     'eps yr',round((f('2027-01-01')/f('2026-01-01')-1)*100,1),'eps rec',round((f('2027-01-01')/f('2024-09-26')-1)*100,1),'eps 30sep',round((f('2027-01-01')/f('2026-09-30')-1)*100,1),'eps 1dec y',round((f('2026-12-01')/f('2025-12-01')-1)*100,1), 'eps 1jan26 y', round((f('2026-01-01')/f('2025-01-01')-1)*100,1))
e=E['nifty_total_market'].dropna(); print('first TM pe',e.index[0], 'micro', E['nifty_microcap_250'].dropna().index[0])
e=E['nifty_50']; print(e['2021-03-28':'2021-04-03'], P['nifty_50']['2021-03-28':'2021-04-03'])
# small less nifty100
for d1,d0 in [('2027-01-01','2026-01-01'),('2026-12-01','2025-12-01'),('2026-01-01','2025-01-01')]:
    r=lambda k:(P[k].loc[:d1].iloc[-1]/P[k].loc[:d0].iloc[-1]-1)*100
    print(d1,round(r('nifty_smallcap_250')-r('nifty_100'),2),round(r('nifty_smallcap_250'),2),round(r('nifty_100'),2))
for d in ['2027-01-01','2026-12-01','2026-01-01']:
    s=P['nifty_total_market'].loc[:d].dropna(); me=s.resample('ME').last().iloc[-10:]; print('tm 10m',d,round((s.iloc[-1]/me.mean()-1)*100,2))
# last 1 yr pharma
k='nifty_pharma'; eps=(P[k]/E[k]).dropna(); print('pharma',round((P[k].iloc[-1]/P[k].loc[:'2026-01-01'].iloc[-1]-1)*100,1), round((eps.iloc[-1]/eps.loc[:'2026-01-01'].iloc[-1]-1)*100,1))
# 12 months ranks
r=(P.iloc[-1]/P.loc['2026-01-01']-1)*100; r=r.dropna().sort_values(); print(len(r)); print(r.head(4).round(2).to_dict(), r.tail(4).round(2).to_dict())
# records since 26 Sep 2024
rec='2024-09-26'; pub=[k for k in P if P[k].loc[:rec].notna().any()]
last={k:P[k].dropna().idxmax() for k in pub}; print(len(pub), sum(v>pd.Timestamp(rec) for v in last.values()), sum(v>pd.Timestamp('2026-12-01') for v in last.values()), sum((v>=pd.Timestamp('2026-01-01'))&(v<=pd.Timestamp('2026-12-01')) for v in last.values()), sum((v>pd.Timestamp(rec))&(v<pd.Timestamp('2026-01-01')) for v in last.values()),'none',sum(v<=pd.Timestamp(rec) for v in last.values()),'higher',sum(P[k].iloc[-1]>P[k].loc[:rec].iloc[-1] for k in pub))
