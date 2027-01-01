from lib import *
al=list(r.Symbol)+[s for s in r1.Symbol if s not in set(r.Symbol)]+[s for s in rn.Symbol if s not in set(r1.Symbol)]
res=[]
for s in al:
    if s not in L or s not in S: continue
    a=S[s];b=L[s]; z=pd.concat([a,b],axis=1).dropna(); z=z[z.index>=T-pd.DateOffset(years=1)]; 
    if len(z)<5: continue
    q0=(z.iloc[:,0]/z.iloc[:,1]-1)*100; res.append((s,q0.abs().max(),q0.abs().idxmax(),q0.iloc[0],len(z)))
x=pd.DataFrame(res,columns=['s','max','d','first','n']).sort_values('max',ascending=False); print(len(x),(x['max']>.5).sum()); print(x.head(40).to_string())
