import sys,os,logging
C=os.getcwd(); sys.path.insert(0,C); logging.disable(50)
from scripts import newlook_night as N
from src.newlook.lib import night, price_to_profit as P, profits
from src.newlook.figures import stock as M
import pandas as pd, numpy as np
night._archive=lambda:None
g=M._whole_ground(N._site()); X=g.inputs
d=pd.read_csv('/tmp/claude-0/s/023438141657/scratchpad/audit2/h4/dec.csv'); d=d[~d.odd&(d.tot.abs()>.01)&(d.own.abs()>=d[['tax','round']].abs().max(axis=1))]
orig=P.of_one_share
def lines(rows,core,mode):
    told=[r for r in rows if P._good(P._outside(r))]
    own,whole=sum(r.f_owners for r in told),sum(r.f_net for r in told)
    gg=min(1.0,max(own/whole,.5)) if whole>0 and own>0 else .75
    return gg,own,whole,len(told)
out=[]
for s in d.s:
    r=X.quarters[X.quarters.symbol==s].tail(13); r=P.with_parts(r.copy(),X); rows=list(r.itertuples())
    t=P.table([s],X).loc[s]; fac=(t['last'] or {}).get('factor',1.0)
    told=[q for q in rows if P._good(P._outside(q))]; now=P._now(X,s)
    gg,own,whole,nt=lines(rows,None,0); many=[q.f_owners/q.eps for q in told if abs(q.eps)>=1]
    four=rows[-4:]; cap={}
    ob=P._borne
    def bo(z,e,g_): cap['g']=g_; return ob(z,e,g_)
    P._borne=bo; P.table([s],X); P._borne=ob; gt=cap.get('g')
    nn=[(round(q.f_owners/q.eps,2) if P._good(P._outside(q)) and q.eps else None) for q in four]
    use=[(None if not P._good(P._outside(q)) else q.f_owners/q.eps if abs(q.eps)>=1 or not many and q.eps else P._median(many) if many else None) for q in four]
    cnt=[P._count_of(X,s,q.quarter_end,now)/fac for q in four]
    # chart with the times' share count
    def total(gx,ns):
        b=ob(rows,rows,gx)[0][-4:]; v=0
        for q,n,bb in zip(four,ns,b):
            if n is None or not P._good(P._outside(q)): return np.nan
            v+=q.eps-((q.f_net-q.core-q.w_once)*gx+bb)/n
        return v/fac
    a=total(gg,use); cn=total(gg,cnt); cg=total(gt,use) if gt else np.nan; cb=total(gt,cnt) if gt else np.nan
    nofil=sum(not P._good(P._outside(q)) for q in four)
    b=t['business_a_share']; ch=float(d[d.s==s].chart.iloc[0])
    out.append((s,round(ch/b-1,3),round(a/b-1,3),round(cn/b-1,3),round(cg/b-1,3),round(cb/b-1,3),round(gt,3) if gt else None,round(gg,3),nofil,[round(u,1) if u else None for u in use],[round(c,1) for c in cnt],[q.eps for q in four]))
for o in out: print(o)
