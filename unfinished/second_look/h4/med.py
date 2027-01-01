import json,statistics as st,pandas as pd
S=json.load(open('sh.json'));print(len(S))
i=S['GLAND'];print(i)
for name,t in [('Healthcare','GLAND'),('Oil','RELIANCE'),('Everyday','EMAMILTD'),('Autos','SANSERA')]:
    for col in (12,11):
        g=[v for v in S.values() if v[col]==S[t][col]]
        if 5<len(g)<200: print(name,col,len(g),'6m',st.median([v[6] for v in g if v[6] is not None]),len([1 for v in g if v[6] is not None]),'12m',st.median([v[7] for v in g if v[7] is not None]),len([1 for v in g if v[7] is not None]))
