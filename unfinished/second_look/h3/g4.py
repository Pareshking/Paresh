from lib import *
q=pd.read_pickle('scr.pkl'); z=pd.to_numeric(q.d200)
o={}
for s in q.index:
    if s not in S: continue
    p=S[s].dropna(); l=L[s].dropna() if s in L else p; v=c[s].dropna() if s in c else p
    f=lambda x,a:(x.iloc[-1]/x.ewm(span=200,adjust=a).mean().iloc[-1]-1)*100
    o[s]=dict(pg=z[s],S0=f(p,False),S1=f(p,True),L0=f(l,False),L1=f(l,True),nS=len(p),nL=len(l))
o=pd.DataFrame(o).T
for k in ('S0','S1','L0','L1'): print(k,(o.pg-o[k]).abs().describe()[['mean','50%','max']].to_dict())
o['d']=(o.pg-o.L1).abs(); print(o.sort_values('d').tail(25).round(2)); print(q.passes.shape)
o['d0']=(o.pg-o.L0).abs(); print(o[(o.nL<400)].sort_values('d0').tail(20).round(2))
