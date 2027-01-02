from base import *
import subprocess,io
from src.engine import signal_tests as st, market_questions as mq, momentum_health as mh
def git(rev,f,**k): return pd.read_csv(io.BytesIO(subprocess.run(['git','show',f'{rev}:{f}'],capture_output=True,cwd=R).stdout),**k)
REV=subprocess.run(['git','rev-list','-1','--before=2026-12-28 12:00','HEAD'],capture_output=True,text=True,cwd=R).stdout.strip(); print('the repo of 28 December:',REV[:9])
def retest(sp,bench,fpi,br,tag,start='2010-01'):
    st_start=pd.Period(start,'M'); thr=pd.Period(sp.month.iloc[-1],'M'); me=lambda s: st.month_end_values(s,thr)
    ema,ten,fh=me(mq._ema_gap_series(bench)),me(mq._ten_month_series(bench)),me(mq._from_high_series(bench))
    q=pd.Series(sp.qualified.values,index=pd.PeriodIndex(sp.month,freq='M')-1).dropna()
    fm=fpi.groupby(fpi.index.to_period('M')).sum(); fm=fm[fm.index<=thr]; a200,a50=me(br.above_200),me(br.above_50)
    Sg={'above 200-day':(ema>0,1),'above 10-month':(ten>0,1),'foreign buying':(fm>=fm.quantile(.75),1),'few qualify':(q<=st.qualify_cut(q),-1),'breadth thin':(a200<=40,-1),'participation jump':((a50-a50.shift(1))>=15,1),'sharp rebound':((fh-fh.shift(1)>=5)&(fh>=-3),-1)}
    idx=pd.PeriodIndex(sp.month,freq='M'); out={}
    for ln,l in {'top100-N500':sp.top-sp.nifty500,'top100-average share':sp.top-sp.ew}.items():
        lead=pd.Series(l.values,index=idx).dropna(); print(f'--- {tag} {ln}')
        for k,(s,sg) in Sg.items():
            d=pd.DataFrame({'on':s.astype(bool)}); d['next']=[lead.get(p+1,np.nan) for p in d.index]; d=d.dropna(); d=d[d.index>=st_start]
            out[(ln,k)]=pg(k+(' (claimed better)' if sg>0 else ' (claimed worse)'),gap(d.on,d.next,d.index.to_timestamp(),12))
    return out
if __name__=='__main__':
    sp=git(REV,'data/momentum_health.csv'); bench=git(REV,'data/benchmarks.csv',parse_dates=['date']).set_index('date')['nifty500'].astype(float).dropna(); fpi=git(REV,'data/nsdl_fpi_daily.csv',parse_dates=['date']).set_index('date')['equity_net'].dropna(); br=git(REV,'data/breadth_history.csv',parse_dates=['date']); br=br[br.universe=='nifty500'].set_index('date')
    retest(sp,bench,fpi,br,'THEN (files of 28 December)')
    # now: everything counted again from the corrected prices, members of their day
    for which in ('new',):
        b=Base(which); px=b.px.loc['2007-06-01':]; M=pd.DataFrame(b.M,b.d,b.c).loc[px.index]
        hist=eh.join_membership('nifty_500',iu.index_history('nifty_500'),b.lists)
        full=b.px; spn=mh.monthly_spreads(full,hist,first_month=pd.Period('1999-06','M')); 
        m5=b.ix0.groupby(b.ix0.index.to_period('M')).last().pct_change()*100; spn['nifty500']=[m5.get(pd.Period(x,'M'),np.nan) for x in spn.month]
        brn=pd.DataFrame({'above_200':mq._share_above_ema(full,200,pd.DataFrame(b.M,b.d,b.c)),'above_50':mq._share_above_ema(full,50,pd.DataFrame(b.M,b.d,b.c))})
        spn.to_pickle(W+f'spreads_{which}.pkl'); brn.to_pickle(W+f'breadth_{which}.pkl')
        c=sp.merge(spn,on='month',suffixes=('_o','_n')); print('months compared',len(c),{k:round(float((c[k+'_o']-c[k+'_n']).abs().max()),2) for k in ('top','bottom','ew')}, 'above_200 largest gap',round(float((br.above_200-brn.above_200).abs().max()),2))
        f2=pd.read_csv(R+'/data/nsdl_fpi_daily.csv',parse_dates=['date']).set_index('date')['equity_net'].dropna(); f2=f2[f2.index<'2027-01-01']
        retest(spn[spn.month>='2010-02'],b.ix0,f2,brn,'NOW (corrected prices, 2010 on)'); retest(spn[spn.month>='1999-08'],b.ix0,f2,brn,'NOW (corrected prices, 1999 on)',start='1999-07')
