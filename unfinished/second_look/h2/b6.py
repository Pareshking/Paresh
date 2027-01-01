from base import *
P=idx().pivot(index='date',columns='key',values='close'); tm=P['nifty_total_market']
g=lambda k,a,b='2027-01-01':(P[k].loc[:b].dropna().iloc[-1]/P[k].loc[a]-1)*100
for n,ks,par in [('mom',['nifty500_momentum_50','nifty200_momentum_30'],'nifty_200'),('qual',['nifty500_quality_50','nifty200_quality_30'],'nifty_200'),('val',['nifty500_value_50','nifty200_value_30'],'nifty_200'),('lowvol',['nifty500_low_volatility_50','nifty100_low_volatility_30'],'nifty_100')]:
    for k in ks: print(n,k,[round(g(k,a)-g('nifty_total_market',a),1) for a in ('2026-12-01','2026-10-01','2026-01-01')],'vs parent',round(g(k,'2026-01-01')-g(par,'2026-01-01'),1), 'own',round(g(k,'2026-01-01'),1))
# by year vs parent
rows=[('Momentum','nifty200_momentum_30','nifty_200'),('Quality','nifty200_quality_30','nifty_200'),('Value','nifty500_value_50','nifty_500'),('LowVol','nifty100_low_volatility_30','nifty_100'),('Alpha','nifty100_alpha_30','nifty_100'),('EW','nifty50_equal_weight','nifty_50')]
Y=lambda k,y:(P[k].loc[:f'{y}-12-31'].dropna().iloc[-1]/P[k].loc[:f'{y-1}-12-31'].dropna().iloc[-1]-1)*100
for n,k,p in rows:
    f=P[k].first_valid_index().year; print(n,P[k].first_valid_index().date(),{y:round(Y(k,y)-Y(p,y),1) for y in range(f+1,2028)})
# relative best lead by price vs nifty500 and parent
for k,p in [('nifty200_momentum_30','nifty_500'),('nifty200_quality_30','nifty_500'),('nifty100_low_volatility_30','nifty_500'),('nifty500_value_50','nifty_500'),('nifty200_momentum_30','nifty_200')]:
    r=(P[k]/P[p]).dropna(); m=r.idxmax(); print(k,p,'max',m.date(),round((pd.Timestamp('2027-01-01')-m).days/30.44,1),'now',round((r.iloc[-1]/r.max()-1)*100,1),'deep',round((r/r.cummax()-1).min()*100,1),(r/r.cummax()-1).idxmin().date())
# sector index next year
