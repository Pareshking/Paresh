import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from h1 import *
r=pickle.load(open(W+'h1.pkl','rb')); qd=q['dates']
v=r['V']; a=v.resample('ME').last().pct_change(); b=pg.resample('ME').last().pct_change(); d=(np.log1p(a)-np.log1p(b))*100
print({str(x)[:7]:round(y,2) for x,y in d.items() if abs(y)>.25})
mb={(x[0],str(D[x[1]])[:10]) for x in r['trades']}|{(C[j],str(D[o[0]])[:10]) for j,o in r['open'].items()}
pb={(t[0],str(qd[t[2]])[:10]) for t in q['trades']}
print('mine not page',sorted(mb-pb,key=lambda x:x[1])); print('page not mine',sorted(pb-mb,key=lambda x:x[1])); print(len(mb),len(pb),len(mb&pb))
ms={(x[0],str(D[x[2]])[:10]) for x in r['trades']}; ps={(t[0],str(qd[t[6]])[:10]) for t in q['trades'] if t[6]}
print('sales: mine not page',sorted(ms-ps,key=lambda x:x[1])); print('page not mine',sorted(ps-ms,key=lambda x:x[1]))
for t in q['trades']:
    if t[0] in('MIRZAINT',) or (t[5]=='money'): print(t[0],str(qd[t[1]])[:10],str(qd[t[2]])[:10],t[3],round(t[4],4),t[5])
