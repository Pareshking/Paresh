from lib import *
j=json.load(open('fig_screener.json'))['DATA']; q=pd.DataFrame(j['r'],columns=j['f']).set_index('s'); q.to_pickle('scr.pkl')
tm=pd.DataFrame(j['lists']['tm']).set_index(0); n1=pd.DataFrame(j['lists']['n1000']).set_index(0); sm=pd.DataFrame(j['lists']['small']).set_index(0)
R=r.set_index('Symbol'); print('rank eq',(R.Rank.reindex(tm.index)==tm[1]).all(), 'set',set(R.index)==set(tm.index)); R1=r1.set_index('Symbol'); print('n1000 rank',(R1.Rank.reindex(n1.index)==n1[1]).all())
Rn=rn.set_index('Symbol'); x=pd.DataFrame({'pg':sm[1],'f':Rn.Rank.reindex(sm.index)}); print('small: not in nano file',x[x.f.isna()].index.tolist(), (x.pg-x.f).value_counts().to_dict())
print('month ago rank 750', (R['Rank (-1M)'].reindex(tm.index)-tm[2]).abs().describe().to_dict())
AR=pd.concat([R,R1[~R1.index.isin(R.index)],Rn[~Rn.index.isin(R.index)&~Rn.index.isin(R1.index)]])
c=lambda a,b,t,n: print(n,'maxdiff',float((a-b).abs().max()),'n>t',int(((a-b).abs()>t).sum()), list((a-b).abs()[lambda z:z>t].index[:12]),'nan mismatch',int((a.isna()!=b.isna()).sum()))
for k,n in (('c1','1M Return'),('c3','3M Return'),('c6','6M Return'),('c12','12M Return')): c(pd.to_numeric(q[k]),AR[n].reindex(q.index)*100,.06,k)
c(pd.to_numeric(q.below),AR['% High'].reindex(q.index),.06,'below'); c(q.close,AR.CMP.reindex(q.index),.006,'close'); c(pd.to_numeric(q.value),AR['Market Cap (Cr)'].reindex(q.index),1,'value'); c(pd.to_numeric(q.d50),AR['% 50 EMA'].reindex(q.index),.02,'d50')
# own returns from S
def ret(s,off):
    t0=T-off; p=S[s].dropna(); a=p[p.index<=t0]; return (p.iloc[-1]/a.iloc[-1]-1)*100 if len(a) else np.nan
for k,o in (('c1',1),('c3',3),('c6',6),('c12',12)):
    a=pd.Series({s:ret(s,pd.DateOffset(months=o)) for s in q.index}); c(a,pd.to_numeric(q[k]),.06,'own '+k)
