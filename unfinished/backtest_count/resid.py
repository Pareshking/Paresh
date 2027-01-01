import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
K=np.load(W+'K.npy'); r=run(maxgap=30,lock=K); d=json.load(open(R+'data/backtest_page.json')); codes=d['codes']
V=r['V']; w=pd.Series(d['line'][0],pd.to_datetime(d['w'])); v=V.reindex(w.index,method='ffill'); q=(v/w); print('mine/page weekly', {str(x)[:10]:round(q[x],4) for x in q.index[::60]}); print(q.loc['2000-02-25':'2000-07-30'].round(4).to_dict())
# labels
bad={}
for b in d['buys']:
    c=codes[b[0]]; 
    if b[12].replace(',','')!=sec[C.index(c)]: bad[c]=(b[12],sec[C.index(c)])
print('labels differ',len(bad),bad)
for c,a,b in [('HOGANAS','2001-09','2002-02'),('CABOTINDIA','2001-04','2002-04'),('CENTAKCHEM','2001-11','2002-03')]:
    x=P[c].loc[a:b].dropna(); print(c,[str(t)[5:10] for t in x.index][:60])
eb=pd.read_pickle(W+'early_bars.pkl')
for c,a,b in [('MIRZAINT','2000-03-27','2000-04-10'),('ASHIMASYN','2000-03-27','2000-04-10')]:
    x=eb[(eb.company==c)&(eb.date>=a)&(eb.date<=b)][['date','open','high','low','close','volume','adj_close','exchange']]; x['lock']=[K[D.get_loc(t),C.index(c)] for t in x.date]; print(c); print(x.to_string())
print('page waits?', [ (codes[b[0]],b[14],b[1],b[2]) for b in d['buys'] if b[14][:7]=='2000-03'])
