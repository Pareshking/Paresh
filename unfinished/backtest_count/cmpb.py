import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json')); codes=d['codes']
pg={}
for b in d['buys']: pg.setdefault(b[1][:7],[]).append((codes[b[0]],b[1],b[2],b[5],b[14]))
r=run(); mine={}
for t in r['trades']: mine.setdefault(str(D[t[1]])[:7],[]).append((t[0],str(D[t[2]])[:10],t[5]))
for j,o in r['open'].items(): mine.setdefault(str(D[o[0]])[:7],[]).append((C[j],'open',o[2]))
both=a=b=0; n0=0
for m in sorted(set(pg)|set(mine)):
    A={x[0]:x for x in pg.get(m,[])}; B={x[0]:x for x in mine.get(m,[])}
    both+=len(set(A)&set(B)); oa=set(A)-set(B); ob=set(B)-set(A); a+=len(oa); b+=len(ob)
    if (oa or ob) and n0<14: n0+=1; print(m,'page only',[A[x] for x in oa],'mine only',[B[x] for x in ob])
print('both',both,'page only',a,'mine only',b)
