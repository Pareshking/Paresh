import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
from var8 import B,pr
K=np.load(W+'K.npy'); d=json.load(open(R+'data/backtest_page.json')); t=d['own']['tries']
for nm,key,kw in [('30 shares','stocks: 30',dict(N=30,keep=135,seccap=12)),('sell below 50-day','sell: below 50-day',dict(exit200=False)),('within 10% of high','buy: within 10% of high',dict(hi_buy=.9)),('keep to place 40','keep to place: 40',dict(keep=40)),('months 6-12','months: 6-12',dict(wt=np.array([0,0,.5,0,.5]))),('10 shares','stocks: 10',dict(N=10,keep=45,seccap=4)),('no lock before 2002','live',dict(lock=np.where((D<'2002-01-01')[:,None],0,K))),('no lock since 2002','live',dict(lock=np.where((D<'2002-01-01')[:,None],K,0)))]:
    r=run(**{**B,'lock':K,**kw}); pr(nm,r); print('     page own.tries',t.get(key))
print('live', d['own']['sets'][0]['y'],[ (s['n'],s['y'],s['t'],s['fall'],s['s']) for s in d['own']['sets']])
