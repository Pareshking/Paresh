import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json')); mm={x[0]:x[1] for x in d['months']}; o=[]
L=d['lists']; r=pickle.load(open(W+'g_locks.pkl','rb'))
for a,b in zip(L[:-1],L[1:]):
    i,j=D.get_loc(a[0]),D.get_loc(b[0]); ps=sum(w for _,w in a[2]); tot=ps+a[1]
    g=sum(w*(F[j,C.index(d['codes'][c])]/F[i,C.index(d['codes'][c])]-1) for c,w in a[2])
    bk=r['books'][i]; gm=sum(w*100*(F[j,C.index(c)]/F[i,C.index(c)]-1) for c,w in bk)
    o.append((b[0][:7],round(tot,2),round(g,2),mm[b[0][:7]],round(mm[b[0][:7]]-g,2),round(gm,2)))
q=pd.DataFrame(o,columns=['month','sum of parts','page list x my prices','page month','diff','my list x my prices']); print(q['diff'].describe()); print(q[q['diff'].abs()>1.2].to_string()); print('parts not 100:',q[(q['sum of parts']-100).abs()>.1].to_string()[:1500])
