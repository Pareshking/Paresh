from t4_signals import *
from src.engine import signal_tests
f2=pd.read_csv(R+'/data/nsdl_fpi_daily.csv',parse_dates=['date']).set_index('date')['equity_net'].dropna(); f2=f2[f2.index<'2026-12-01']
def one(which):
    b=Base(which); hist=eh.join_membership('nifty_500',iu.index_history('nifty_500'),b.lists); s=mh.monthly_spreads(b.px,hist,first_month=pd.Period('1999-06','M')); m5=b.ix0.groupby(b.ix0.index.to_period('M')).last().pct_change()*100; s['nifty500']=[m5.get(pd.Period(x,'M'),np.nan) for x in s.month]; m=pd.DataFrame(b.M,b.d,b.c); br=pd.DataFrame({'above_200':mq._share_above_ema(b.px,200,m),'above_50':mq._share_above_ema(b.px,50,m)}); s=s[(s.month>='2010-02')&(s.month<='2026-11')]; return retest(s,b.ix0,f2,br,which)
a,b=one('old'),one('new')
print('LARGEST DIFFERENCE, same months', {k[1]+'/'+k[0][7:12]:round(b[k]['gap']-a[k]['gap'],2) for k in a})
