import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json'))
r=pickle.load(open(W+'g_locks.pkl','rb')); V=r['V']
q=pd.DataFrame(d['lists']); ends=[D.get_loc(x[0]) for x in d['lists']]
# my month from books vs my account
o=[]
for i,j in zip(ends[:-1],ends[1:]):
    g=sum(w*100*(F[j,C.index(c)]/F[i,C.index(c)]-1) for c,w in r['books'][i]) if i in r['books'] else np.nan
    o.append((str(D[j])[:7],round(g,2),round((V.iloc[j-ends[0]]/V.iloc[i-ends[0]]-1)*100,2)))
o=pd.DataFrame(o,columns=['m','book','acct']); o['x']=o.acct-o.book; print(o[o.x.abs()>1.2].to_string())
i=D.get_loc(pd.Timestamp('2007-02-28')); print([(C[j],str(D[a])[:10],round(q_,3),round(p,2),round(F[a,j],2)) for a,j,q_,p in r['tl'] if i<=a<i+25]); print(V.loc['2007-02-26':'2007-04-04'].round(0).to_dict())
half=[(C[j],str(D[a])[:10],round(p/F[a,j],2)) for a,j,q_,p in r['tl'] if abs(p/F[a,j]-1)>.01]; print('sold at half',half)
