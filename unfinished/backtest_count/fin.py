import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
import mine4 as mm
from mine4 import *
from h1 import B,K
from tax import after
for nm,kw in (('January',{}),('December',dict(keep=40,exit200=False)),('Jan free',dict(lock=None)),('Jan one price only',dict(lock=np.where(abs(K)==2,K,0)))):
    r=run(**{**B,'lock':K,**kw}); z=after(r,ded='law'); print(nm,*map(str,stats(r)),'2010',stats(r,'2009-12-31')[0],'tax',*map(str,stats(z)),'2010',stats(z,'2009-12-31')[0],'sold',len(r['trades']),flush=True)
d=json.load(open(W+'live_1_shares_30.json')); big=[(t[0],t[1],round(t[11],2)) for t in d['trades'] if t[11]>3.6]; print('30 shares: purchases over 3.6%:',len(big),'of',len(d['trades']),sorted(big,key=lambda x:x[1])[:3],sorted(big,key=lambda x:x[1])[-3:])
