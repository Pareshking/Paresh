from mine import *
import time; t0=time.time(); ref='origin/main'; L=Lists(ref); lab=labels(ref); P=closes(); print(P.shape,P.index[-1],round(time.time()-t0,1))
B=json.loads(git(ref,'data/record_books.json')); K={'recommendation':'shadow'}
for sys_ in RULE:
    b=B[K.get(sys_,sys_)]['2026-11']['book'] if K.get(sys_,sys_) in B else B['750']['2026-11']['book']
    last=max(r['Period Start'] for r in b); H=[r['Symbol'] for r in b if r['Period Start']==last and r['Weight %']>0]
    kept={}; R=RULE[sys_]; s=T('2026-11-30'); q=table(P,s,L.of(sys_,s),R.get('wt','live'),R.get('skip',0),onbefore=False)
    k,n,pl=choose(q,H,lab,**R); print('##',sys_,'members',len(L.of(sys_,s)),'scored',int(q.score.notna().sum()),'held',len(H),'| kept',len(k),'| DEC new',n,'| sold',[h for h in H if h not in k])
print(round(time.time()-t0,1))
