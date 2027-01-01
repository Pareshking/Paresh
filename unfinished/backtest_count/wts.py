import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json')); r=pickle.load(open(W+'g_locks.pkl','rb')); n0=0
for l in d['lists']:
    i=D.get_loc(l[0]); 
    if l[0]<'2010' or i not in r['books']: continue
    a={d['codes'][x]:y for x,y in l[2]}; b={x:y*100 for x,y in r['books'][i]}; w={c:round(b.get(c,0)-a.get(c,0),2) for c in set(a)|set(b) if abs(b.get(c,0)-a.get(c,0))>.45}
    ca=l[1]; cb=100-sum(b.values())
    if w or abs(ca-cb)>.6: n0+=1; print(l[0],'cash page',ca,'mine',round(cb,2),w) if n0<30 else None
print(n0)
