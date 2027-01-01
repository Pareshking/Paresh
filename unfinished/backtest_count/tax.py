"""After tax, my own: lots first in first out, a tax year April to March, today's rates with the cess, losses set off and carried 8 years, tax paid out of the account at 31 March."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
from var8 import B
K=np.load(W+'K.npy')
def after(r,st=.208,lt=.13,stt=.5*.003*2/3,ded=True,final=False):
    V=r['V']; lots={}; g=[]
    for i,j,q,p in r['tl']:
        c=cost(D[i]); nonstt=max(c-.001,0) if ded=='law' else c if ded else 0
        if q>0: lots.setdefault(j,[]).append([i,q,p*(1+nonstt)])
        else:
            q=-q
            while q>1e-12 and lots.get(j):
                l=lots[j][0]; t=min(q,l[1]); g.append((i,(p*(1-nonstt)-l[2])*t,(D[i]-D[l[0]]).days>365)); l[1]-=t; q-=t
                if l[1]<=1e-12: lots[j].pop(0)
    f=1.; fac=pd.Series(1.,V.index); cs=[];cl=[]; fy=lambda t:t.year+(t.month>=4); by={}
    for i,x,long in g: by.setdefault(fy(D[i]),[0,0])[1 if long else 0]+=x
    last=fy(V.index[-1])
    if final:
        for j,ls in lots.items():
            for l in ls: by.setdefault(last,[0,0])[1 if (V.index[-1]-D[l[0]]).days>365 else 0]+=(F[len(D)-1,j]-l[2])*l[1]
    for y in range(fy(V.index[0]),last+1):
        s,l=by.get(y,[0,0]); cs=[(a,b) for a,b in cs if y-a<=8]; cl=[(a,b) for a,b in cl if y-a<=8]
        ns=s; nl=l
        if ns<0: u=min(-ns,max(nl,0)); nl-=u; ns+=u
        if nl<0: cl.append((y,-nl)); nl=0
        if ns<0: cs.append((y,-ns)); ns=0
        k2=[]
        for a,b in cs:
            u=min(b,ns); ns-=u; b-=u; u=min(b,nl); nl-=u; b-=u
            if b>1e-9:k2.append((a,b))
        cs=k2;k2=[]
        for a,b in cl:
            u=min(b,nl); nl-=u; b-=u
            if b>1e-9:k2.append((a,b))
        cl=k2; tax=ns*st+nl*lt; e=V.loc[:f'{y}-03-31']
        if y==last and V.index[-1]<pd.Timestamp(f'{y}-03-31') and not final: 
            fac.iloc[-1]*=1-tax/V.iloc[-1]; continue
        k=V.index.searchsorted(pd.Timestamp(f'{y}-03-31'),side='right')-1; fac.iloc[k:]*=1-tax/V.iloc[k]
    return V*fac
if __name__=='__main__':
    for nm,kw in (('jan',{}),('dec',dict(keep=40,exit200=False))):
        r=run(**{**B,'lock':K,**kw}); print(nm,'before',stats(r)[0],stats(r,'2009-12-31')[0])
        for a,x in (('all costs off the gain',dict(ded=True)),('costs without the securities tax',dict(ded='law')),('costs not off the gain',dict(ded=False)),('law, all sold at the end',dict(ded='law',final=True))): z=after(r,**x); print('  ',a,stats(z),'since 2010',stats(z,'2009-12-31')[0])
