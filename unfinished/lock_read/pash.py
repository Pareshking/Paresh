# PASHUPATI held until 24 December instead of sold on 1 December; the last purchases wait for its money (my own account)
from mine import *
ref='origin/main'; ren=renames(ref); L=Lists(ref); lab=labels(ref); P=joined(closes('screener'),ren); r=pd.read_pickle(S+'lock/mine_screener.pkl')['nano']; B=json.loads(git(ref,'data/record_books.json'))['nano']['2026-11']['book']
def go(wait):
    A=Account(P); f=None; per=sorted({x['Period Start'] for x in B}); pr=None
    for a,nx in zip(per,per[1:]+['2026-12-01']):
        h=[ren.get(x['Symbol'],x['Symbol']) for x in B if x['Period Start']==a and x['Weight %']>0]
        if pr: A.mark(pr,a)
        A.equal(T(a),h,1/20); f=f or A.reset; A.mark(a,nx); pr=a
    A.reset=f; d=T('2026-12-01'); v0=A.val(T('2026-11-30')); w=A.weights(d)['PASHUPATI']; k=list(r['dec']['kept']); new=list(r['dec']['new'])
    if not wait: A.drift(d,k,new,20,lab); return (A.val(T('2026-12-31'))/v0-1)*100,w
    px=A.F; 
    for c in list(A.sh):
        if c not in k and c!='PASHUPATI': A.cash+=A.sh.pop(c)*px.at[d,c]*(1-C)
    left=[]; full=min(A.reset/20,(A.cash+A.sh['PASHUPATI']*px.at[d,'PASHUPATI']*(1-C))/(1+C)/len(new))
    for c in new:
        a=min(full,A.cash/(1+C)); 
        if a>1e-6: A.sh[c]=a/px.at[d,c]; A.cash-=a*(1+C)
        if a<full-1e-9: left.append((c,full-a))
    e=T('2026-12-24'); A.cash+=A.sh.pop('PASHUPATI')*px.at[e,'PASHUPATI']*(1-C)
    for c,a in left:
        a=min(a,A.cash/(1+C)); A.sh[c]=A.sh.get(c,0)+a/px.at[e,c]; A.cash-=a*(1+C)
    return (A.val(T('2026-12-31'))/v0-1)*100,left
print('sold at once',go(False)); print('waits',go(True))
