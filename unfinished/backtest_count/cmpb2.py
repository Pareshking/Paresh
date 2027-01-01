import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json')); codes=d['codes']
# by signal month: page b[14] is the signal day
pg={}
for b in d['buys']: pg.setdefault(b[14][:7],{})[codes[b[0]]]=(b[1],b[2],round(b[3],1),b[15])
def cmp(r,show=14,frm='1999'):
    mine={}
    sg={}
    L=[(t[0],t[1],t[2],t[3]) for t in r['trades']]+[(C[j],o[0],None,None) for j,o in r['open'].items()]
    for c,i,o,x in L:
        e=[e for e in ENDS if e<=i][-1]; mine.setdefault(str(D[e-1])[:7],{})[c]=(str(D[i])[:10],str(D[o])[:10] if o else 'held',None if x is None else round(100*x,1))
    both=a=b=0;n0=0;same=0
    for m in sorted(set(pg)|set(mine)):
        A=pg.get(m,{});B=mine.get(m,{}); x=set(A)&set(B); both+=len(x); same+=sum(A[c][:2]==B[c][:2] or (A[c][1] is None and B[c][1]=='held') for c in x); oa={c:A[c] for c in set(A)-set(B)}; ob={c:B[c] for c in set(B)-set(A)}; a+=len(oa);b+=len(ob)
        ds=[(c,A[c],B[c]) for c in x if A[c][:2]!=B[c][:2] and not(A[c][1] is None)]
        if (oa or ob or ds) and n0<show and m>=frm: n0+=1; print(m,'PAGE',oa,'MINE',ob,'DATES',ds)
    print('both',both,'page only',a,'mine only',b,'same dates',same)
if __name__=='__main__':
    K=np.load(W+'K.npy'); r=pickle.load(open(W+'g_locks.pkl','rb')); cmp(r,60,sys.argv[1] if len(sys.argv)>1 else '1999')
