from lib import *
q=pd.read_pickle('scr.pkl'); Vv=sp.xs('Volume',axis=1,level=1); val=(S*Vv/1e7)
LV=pd.read_parquet(F+'nse_long_value.parquet')
a=val.iloc[-20:].median(); b=LV.iloc[-20:].median()
z=pd.DataFrame({'pg':pd.to_numeric(q.traded),'S':a.reindex(q.index),'L':b.reindex(q.index)}); 
print((z.pg/z.S-1).abs().describe(), (z.pg/z.L-1).abs().describe()); print(z[(z.pg/z.S-1).abs()>.02].head(30))
busy=(val.iloc[-1]/val.iloc[-21:-1].mean()); bm=(val.iloc[-1]/val.iloc[-20:].mean()); bmed=(val.iloc[-1]/a)
t=q[q.index.isin(r.Symbol)]; 
for n,y in (('mean prev20',busy),('mean20',bm),('med20',bmed)): print(n,(y.reindex(t.index)>=1.5).sum(),'pg',pd.to_numeric(t.busy).sum(), [s for s in t.index if (y[s]>=1.5)!=bool(t.busy[s])][:12])
# new highs/lows
last20=S.index[-20:]
def nhl(P,s,cols):
    p=P[s].dropna(); hit_h=[];hit_l=[]
    for d in last20:
        if d not in p.index: continue
        w=p[(p.index>=d-pd.DateOffset(years=1))&(p.index<=d)]
        if len(w)<126: continue
        if p[d]>=w.max()*.999: hit_h.append(d)
        if p[d]<=w.min()*1.001: hit_l.append(d)
    return (hit_h[-1] if hit_h else None, hit_l[-1] if hit_l else None,len(p))
H={s:nhl(S,s,0) for s in t.index}
h=pd.DataFrame(H,index=['h','l','n']).T; print(last20[0],'high',h.h.notna().sum(),'low',h.l.notna().sum(),'pg',t.high.notna().sum(),t.low.notna().sum())
ph=pd.to_datetime(t.high);pl=pd.to_datetime(t.low)
print('h diff',[(s,str(h.h[s])[:10],str(ph[s])[:10],h.n[s]) for s in t.index if (pd.isna(h.h[s])!=pd.isna(ph[s])) or (pd.notna(ph[s]) and h.h[s]!=ph[s])][:20]); print('l diff',[(s,str(h.l[s])[:10],str(pl[s])[:10],h.n[s]) for s in t.index if (pd.isna(h.l[s])!=pd.isna(pl[s])) or (pd.notna(pl[s]) and h.l[s]!=pl[s])][:20])
print('on last day',(h.h==T).sum(),(h.l==T).sum())
# PTC low without dividend
p=L['PTC'].dropna(); w=p[p.index>=T-pd.DateOffset(years=1)]; print('PTC L low',w.min(),w.idxmin(),'last20 min',p[p.index.isin(last20)].min(), p[p.index.isin(last20)].idxmin(),'high',w.max(),'below',p.iloc[-1]/w.max()-1); ps=S['PTC'].dropna(); w=ps[ps.index>=T-pd.DateOffset(years=1)];print('S',w.min(),w.idxmin(),w.max(),ps.iloc[-1]/w.max()-1)
print(q.loc['PTC'].to_dict())
