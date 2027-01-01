import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
t=pd.read_csv(R+'data/reference/nse/index_total_return.csv',parse_dates=['date']).set_index('date')['nifty_500'].dropna(); b=pd.read_csv(R+'data/benchmarks.csv',parse_dates=['date']).set_index('date')['nifty500']
a=t.loc[:'1999-06-30'].iloc[-1]; z=t.iloc[-1]; e=t.index[-1]; Y=(e-pd.Timestamp('1999-06-30')).days/365.25
print('TRI ends',e.date(),'a year to there',((z/a)**(1/Y)-1)*100,'stretched with price to 31 Dec',((z/a*b.iloc[-1]/b.loc[e])**(1/27.50445)-1)*100,'from 2010',((z/t.loc[:'2009-12-31'].iloc[-1]*b.iloc[-1]/b.loc[e])**(1/17)-1)*100, ((z/t.loc[:'2009-12-31'].iloc[-1])**(1/((e-pd.Timestamp('2009-12-31')).days/365.25))-1)*100)
print('TRI/price before 2003', (t/b.reindex(t.index)).loc[['1999-06-30','2000-06-30','2001-06-29','2002-06-28','2003-06-30','2009-12-31']].round(4).to_dict())
