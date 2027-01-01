import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json')); codes=d['codes']
B=[(codes[b[0]],b[14],b[4],b[5],b[8],b[9]) for b in d['buys']]; print(d['buys'][5]); 
S2={str(D[e-1].date()):e for e in ENDS}
def places(pull,hist=False,mode='clip',mem='fill',sdmode=0):
    diff={4:[],5:[]}; cache={}
    for c,sg,p4,p5,_,_ in B:
        e=S2.get(sg); 
        if e is None: continue
        if e not in cache:
            s=e-1; m=M[e] if mem=='fill' else M[s] if mem=='sig' else M[min(e+1,n-1)]; sc,q=scores(e,1,m,pull); 
            if D[e]<pd.Timestamp('2010-01-01'): sc=np.where(hole(s)>30,np.nan,sc)
            pb=np.isfinite(sc)&(X[s]>=.8*q['hi'])&(X[s]>E50[s]); cache[e]=np.where(pb,sc,-9)
        v=cache[e]; j=C.index(c); pl=(v>v[j]).sum()+1 if v[j]>-9 else 999
        for a,b in ((4,p4),(5,p5)): diff[a].append(pl-b)
    return {a:(float(np.mean(np.array(x)==0)),float(np.mean(np.abs(x)<=1)),float(np.mean(np.array(x)>900))) for a,x in diff.items()}
for pull in ((.01,.99),(.02,.98),(.025,.975),(.05,.95),(0,1)): print(pull,places(pull))
for mem in('sig','next'): print(mem,places((.01,.99),mem=mem))
