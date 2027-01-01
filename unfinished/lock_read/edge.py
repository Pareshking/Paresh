from mine import *
ref='origin/main'; ren=renames(ref); L=Lists(ref); lab=labels(ref); A=joined(closes('screener'),ren); N_=joined(closes('nse'),ren); N=N_.join(A[[c for c in A if c not in N_]])
m={ren.get(c,c) for c in L.of('1000',T('2026-11-30'))}; s=T('2026-11-30')
for k,P in(('screener',A),('nse',N)):
    q=table(P,s,m,onbefore=False); ok=(q.px>=.8*q.hi)&(q.px>q.e50)&q.score.notna(); pl=q[ok].score.rank(ascending=False).astype(int); print(k,len(pl),{c:(int(pl.get(c,0)),round(q.score[c],5)) for c in('KPL','SANSERA')},'near the 40th:',[(c,round(q.score[c],5)) for c in pl[(pl>=38)&(pl<=43)].sort_values().index])
c=[x for x in A if x in N_]; r=(A[c]/N_[c]); d=(r/r.shift()-1).abs().loc['2025-11-20':'2026-11-30']; x=d.max(); print('shares whose two price files part by over 1% on a day:',x[x>.01].sort_values(ascending=False).round(3).head(25).to_dict())
