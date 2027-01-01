import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from why2 import *
rk('2000-02',['ICICI','TVSELEC','ICICIBANK']); rk('1999-09',['TNPL','ATLASCYCLE']); rk('2000-08',['BALAJIDIST']); rk('2001-04',['NATIONALUM','EIHOTEL']); rk('2001-12',['E-SERVEINT','CENTAKCHEM']); rk('2000-05',['ELGIEQUIP'])
for m in ('2000-02','2000-03','2000-05','2000-08','2001-04'):
    e=[e for e in ENDS if str(D[e])[:7]==m][0]; l=[x for x in d['lists'] if x[0][:7]==m][0]
    print(m,'page cash',l[1],'n',len(l[2]),'mine',len(r['books'][e]),'cash',round(1-sum(x[1] for x in r['books'][e]),3),[w for w in r['waited'] if ENDS[ENDS.index(e)]<=w[3]<ENDS[ENDS.index(e)+1]])
