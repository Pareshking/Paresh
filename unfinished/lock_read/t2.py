from mine import *
ref='origin/main'; L=Lists(ref); lab=labels(ref); P=closes(); s=T('2026-11-30'); m=L.of('nano',s)
for c in ['ALIVUS','SHUKRAPHAR','KDDL']:
    print(c,c in m,c in P, P[c].loc['2026-10-28':'2026-12-04'].round(2).tolist() if c in P else '')
q=table(P,s,m,onbefore=False); q['pl']=q.score.rank(ascending=False); print(q.loc[[c for c in ['ALIVUS','SHUKRAPHAR','KDDL','HMAAGRO','RPEL'] if c in q.index]].round(3).to_string())
old=pd.read_pickle(S+'p7_work/out/old__rec.pkl')
t=old['nano']['tradebook']; print(t[t.Symbol.isin(['ALIVUS','SHUKRAPHAR'])].to_string())
