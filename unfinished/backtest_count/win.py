import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
import mine4 as mm
from mine4 import *
from h1 import B,K
d=json.load(open(W+'v2/new.json')); cd=d['codes']; 
r=run(**{**B,'lock':K}); mine={(t[0],str(D[t[1]].date())):(round(t[3]*100,2),str(D[t[2]].date())) for t in r['trades']}
pg={(cd[b[0]],b[1]):(b[3],b[2],b[15],b[16]) for b in d['buys']}
print(len(mine),len(pg),list(pg)[:2],list(mine)[:2])
c=[(k,mine[k],pg[k]) for k in mine if k in pg and pg[k][1]==mine[k][1]]; print('same share, same two days',len(c)); x=sorted(c,key=lambda t:-abs(t[1][0]-t[2][0])); 
for t in x[:12]: print(t)
print('sum of gaps',sum(t[2][0]-t[1][0] for t in c))
o=[(k,pg[k]) for k in pg if k not in mine or mine[k][1]!=pg[k][1]]; print('others',len(o),sorted([(k,v[0]) for k,v in o if v[1]],key=lambda t:-abs(t[1]))[:6]); w=sorted([v[0] for v in pg.values() if v[1]],reverse=True)[:10]; print('best page',w,'best mine',sorted([v[0] for v in mine.values()],reverse=True)[:10])
