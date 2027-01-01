import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
import why2
from why2 import *
r=pickle.load(open(W+'f_locks.pkl','rb')); why2.r=r; sec=SECS['page']; why2.sec=sec
d=json.load(open(R+'data/backtest_page.json'))
for m,names in [('2006-01',['BHEL','ABB']),('2013-03',['WOCKPHARMA','ASIANPAINT']),('2009-03',['BAJAJ-AUTO','ALLCARGO']),('2022-01',['SUZLON','POWERINDIA']),('2024-02',['SUNPHARMA','TMPV']),('2014-06',['SIMPLEXINF','BEL'])]: rk(m,names)
def book(m):
    e=[e for e in ENDS if str(D[e])[:7]==m][0]; a={d['codes'][x]:y for x,y in [l for l in d['lists'] if l[0][:7]==m][0][2]}; b={x:y*100 for x,y in r['books'][e]}; f=ENDS[ENDS.index(e)+1]
    o=[]
    for c in set(a)|set(b): x=F[f,C.index(c)]/F[e,C.index(c)]-1; o.append((c,round(a.get(c,0),2),round(b.get(c,0),2),round(x*100,1),round((b.get(c,0)-a.get(c,0))*x,2)))
    print(m,sorted(o,key=lambda t:-abs(t[4]))[:5])
for m in('2007-02','2002-01','2003-03','2003-04','2009-04','2007-08','2000-03'): book(m)
