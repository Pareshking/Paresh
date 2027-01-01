import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
b,w=pickle.load(open(W+'decbooks.pkl','rb')); r=pickle.load(open(W+'h5dec.pkl','rb')); P2={str(D[i])[:10]:{c:round(x*100,2) for c,x in v} for i,v in r['books'].items()}
for d in sorted(P2)[:14]:
    if d not in b: print(d,'none'); continue
    x,y=P2[d],b[d]; df={c:(x.get(c,0),y.get(c,0)) for c in {*x,*y} if abs(x.get(c,0)-y.get(c,0))>.15}
    print(d,'held',len(x),len(y),'in shares',round(sum(x.values()),1),round(sum(y.values()),1),df if len(df)<9 else str(df)[:420])
print([a for a in w if a[2]<'2000-06-01'])
