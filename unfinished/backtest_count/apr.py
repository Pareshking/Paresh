import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
K=np.load(W+'K.npy'); r=run(maxgap=30,lock=K,lab='page'); e=[e for e in ENDS if str(D[e])[:7]=='2000-03'][0]
print('sales',[(C[j],str(D[i])[5:10],round(q*p,2)) for i,j,q,p in r['tl'] if e<=i<e+12 and q<0]); print('buys',[(C[j],str(D[i])[5:10],round(q*p/r['V'].iloc[i-ENDS[0]]*100,2)) for i,j,q,p in r['tl'] if e<=i<e+12 and q>0]); print('V',r['V'].loc['2000-03-28':'2000-04-12'].round(2).to_dict())
d=json.load(open(R+'data/backtest_page.json')); print(d['J']['stuck'], [l for l in d['lists'] if l[0][:7]=='2000-03'][0][:2], [(d['codes'][a],b) for a,b in [l for l in d['lists'] if l[0][:7]=='2000-03'][0][2]])
for c in ('IPRINGS','MIRZAINT','RELIANCE','DRREDDY','BAJAJHIND','ASHIMASYN'): print(c,K[e:e+7,C.index(c)])
