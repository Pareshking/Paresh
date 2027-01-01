from base import *
a=idx(); p=a.pivot(index='date',columns='key',values='close')
print(p.index[-3:], len(p.columns))
print([k for k in p.columns])
w=['nifty_50','nifty_500','nifty_total_market','nifty_midcap_150','nifty_smallcap_250','nifty_microcap_250','nifty_next_50','nifty_100']
w=[k for k in w if k in p.columns]; print(w)
q=p[w].ffill()
L=q.iloc[-1]
def at(d): return q.loc[:d].iloc[-1]
for n,d in [('day','2026-12-31'),('week25','2026-12-25'),('1Dec','2026-12-01'),('30Nov','2026-11-30'),('1Oct','2026-10-01'),('30Sep','2026-09-30'),('1Jul','2026-07-01'),('1Jan26','2026-01-01'),('31Dec25','2025-12-31'),('rec','2024-09-26')]:
    print(n,q.loc[:d].index[-1].date(),((L/at(d)-1)*100).round(2).to_dict())
for k in w:
    s=q[k].dropna(); m=s.idxmax(); y=s['2026-01-01':]; print(k,len(s),'rec',m.date(),s.max(),round((s.iloc[-1]/s.max()-1)*100,2),'1y hi',y.idxmax().date(),y.max(),round((s.iloc[-1]/y.max()-1)*100,2),'last',s.iloc[-1])
    me=s.resample('ME').last(); me10=list(me.iloc[-10:]); 
    print('  10m', me.index[-10:][0].date(), round((s.iloc[-1]/np.mean(me10)-1)*100,2), 'ema200',round((s.iloc[-1]/s.ewm(span=200,adjust=False).mean().iloc[-1]-1)*100,2),'sma200',round((s.iloc[-1]/s.iloc[-200:].mean()-1)*100,2))
