import sys,pickle;S='/tmp/claude-0/s/193589310734/scratchpad/';sys.path.insert(0,S+'an/exit/A')
import ex as A,numpy as np
s=A.src;a="                old_ok = ok.copy()";assert s.count(a)==1
import types
i=s.index("                ok = ok & q[\"gate\"][m]\n")+len("                ok = ok & q[\"gate\"][m]\n")
s=s[:i]+'                if v.get("fn") is not None:\n                    ok &= v["fn"](m, i, q)\n'+s[i:]
exec(compile(s,'mrx','exec'),A.mr.__dict__);A.mr.types_ns=types.SimpleNamespace
RX=None;C={}
def load(w):
    global RX;D=A.load(w);A.D=D;RX=np.load(S+w+'/react.npy');C.clear();return D
def pct(m,i,q):
    if i not in C or C[i][0]!=len(q['at']):
        x=np.where(q['mem'][m],RX[i],np.nan);o=np.full(len(x),np.nan);ok=np.isfinite(x)
        if ok.sum()>=40:o[ok]=np.argsort(np.argsort(x[ok]))/(ok.sum()-1)
        C[i]=(len(q['at']),o)
    return C[i][1]
P=lambda c:pct(c.m,c.i,c.q)
dis=lambda c,j,x=.25:P(c)[j]<=x
lik=lambda c,j:P(c)[j]>=.75
pl=lambda c,j:c.place.get(j,10**6)
g90=A.good
def r1(c):return {j for j in g90(c) if not(pl(c,j)>=60 and dis(c,j))}
def far(c,f):return {j for j in c.book if 90<=pl(c,j)<150 and f(c,j)}
def r2(c):return g90(c)|far(c,lambda c,j:not dis(c,j))
def r3(c):return g90(c)|far(c,lik)
def r4(c):return {j for j in g90(c) if not dis(c,j)}
def r5(c):return {j for j in g90(c) if not dis(c,j,.10)}
def r6(c):return r1(c)|far(c,lambda c,j:not dis(c,j))
V={'baseline':{},'R1 61-90 if disliked':{'ex':r1},'R2 91-150 only if disliked':{'ex':r2},'R3 91-150 kept if liked':{'ex':r3},'R4 any if disliked':{'ex':r4},'R5 any, worst tenth':{'ex':r5},'R6 R1+R2':{'ex':r6},'B1 disliked not bought':{'fn':lambda m,i,q:~(pct(m,i,q)<=.25)},'ref place 150':{'keep':150}}
A.V=V
if __name__=='__main__':
    w=sys.argv[1];load(w);o={}
    for k in(0,3,6,9,12):
        for n in V:
            for t in(1.,2.):
                C.clear() if n=='baseline' and t==1. else None;o[n,k,t]=A.one(n,k,t)
    pickle.dump(o,open(S+f'res/out.{w}.pkl','wb'));print(w,len(o))
