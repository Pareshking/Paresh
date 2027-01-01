from lib import *
q=pd.read_pickle('scr.pkl')
for s in ('RELINFRA','MBECL'):
    print(s,q.loc[s][['n','d50','d200','below','c12','c6','c1','dd','marks','traded']].to_dict(), s in set(r1.Symbol), s in set(rn.Symbol)); 
    for P,n in ((c,'c'),(L,'L'),(S,'S')):
        if s in P:
            p=P[s]; w=p[p.index>=T-pd.DateOffset(years=1)]; print(n,'last yr have',w.notna().sum(),'of',len(w),'max',w.max(),w.idxmax(), 'mean200',p.dropna().iloc[-200:].mean(), 'ffill ewm',p.ffill().ewm(span=200,adjust=True).mean().iloc[-1],'last',p.iloc[-1]); g=p.index[p.isna()&(p.index>='2025-06-01')]; print('   gaps',len(g),g[:3],g[-3:])
