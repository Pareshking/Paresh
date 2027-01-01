from lib import *
J=json.load(open('fig_screener.json'))['DATA']['lists']; q=pd.read_pickle('scr.pkl')
H={l:[x[0] for x in J[l] if x[5]] for l in J}; print({l:(len(H[l]),float(q.loc[H[l]].traded.median())) for l in H},'share',len(set(H['tm'])&set(H['n1000'])))
t=q.loc[[x[0] for x in J['tm']]]; h=q.loc[H['tm']]
print('growth median held',pd.to_numeric(h.profit).median(), h[['n','profit','profit_why','times','times_why','marks']].to_string())
for s in ['ITC']:
    for P,n in ((S,'S'),(L,'L')):
        p=P[s].dropna(); print(n,p.index[0],len(p),p.ewm(span=200,adjust=False).mean().iloc[-1],p[p.index>='2024-10-01'].ewm(span=200,adjust=False).mean().iloc[-1],p.ewm(span=50,adjust=False).mean().iloc[-1])
# rows: pages' d200 vs S
p=S.loc[:,[s for s in t.index]]; e=p.apply(lambda s:s.dropna().ewm(span=200,adjust=False).mean().iloc[-1]); d=(p.iloc[-1]/e-1)*100
z=pd.to_numeric(t.d200); print('d200 diff',(z-d).abs().describe()); 
el=L.reindex(columns=t.index).apply(lambda s:s.dropna().ewm(span=200,adjust=False).mean().iloc[-1]); dl=(L.reindex(columns=t.index).iloc[-1]/el-1)*100; print('vs L',(z-dl).abs().describe()); print([ (s,z[s],round(dl[s],2)) for s in t.index if pd.notna(z[s]) and (z[s]>0)!=(dl[s]>0)][:30])
