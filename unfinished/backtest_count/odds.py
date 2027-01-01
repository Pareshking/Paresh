import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json')); mo=pd.DataFrame(d['months'],columns=['m','jan','dec','ix']).set_index('m')
def a(c,f,t): x=mo.loc[f:t,c]; return ((1+x/100).prod()**(12/len(x))-1)*100
for f,t in [('2022-01','2026-11'),('2022-01','2026-12'),('2024-07','2026-11'),('2024-07','2026-12'),('2024-07','2026-10'),('2010-01','2026-11'),('2024-01','2026-12')]: print(f,t,'jan',round(a('jan',f,t),2),'dec',round(a('dec',f,t),2),'ix',round(a('ix',f,t),2),'lead',round(a('jan',f,t)-a('ix',f,t),2))
h=pd.read_parquet(R+'data/nse_indices_history.parquet'); rc=pd.read_csv(R+'data/nse_indices_recent.csv'); print([k for k in h.key.unique() if 'moment' in k])
h=pd.concat([h[['date','key','close']],rc[['date','key','close']].assign(date=lambda x:pd.to_datetime(x.date))]); p=h.drop_duplicates(['date','key']).pivot(index='date',columns='key',values='close')
for k,b,f in [('nifty200_momentum_30','nifty_200','2020-08-25'),('nifty_midcap150_momentum_50','nifty_midcap_150','2022-08-17'),('nifty500_momentum_50','nifty_500','2024-06-05')]:
    c=[x for x in p.columns if x.replace('_','')==k.replace('_','')]; q=[x for x in p.columns if x.replace('_','')==b.replace('_','')]
    if not c or not q: print('no',k,b,c,q); continue
    for e in('2026-11-30','2026-12-24','2026-12-31'):
        s=p.loc[f:e,[c[0],q[0],'nifty_500']].dropna(); y=(s.index[-1]-s.index[0]).days/365.25; g=((s.iloc[-1]/s.iloc[0])**(1/y)-1)*100; print(c[0],s.index[0].date(),e,s.index[-1].date(),g.round(2).tolist(),'lead',round(g.iloc[0]-g.iloc[1],2))
s=p[[x for x in p.columns if x.replace('_','')=='nifty200momentum30']+['nifty_500']].loc['2023-12-29':].dropna(); g=((s.iloc[-1]/s.iloc[0])**(1/3)-1)*100; print('last three years',g.round(2).to_dict()); print('page m30',d['F']['m30'])
