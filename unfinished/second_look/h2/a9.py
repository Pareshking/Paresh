from base import *
print(list(MH['indices'])); 
r=pd.read_parquet(F+'rankings.parquet').set_index('Symbol')
fm=pd.read_parquet(D+'former_member_prices.parquet'); print(fm.index[-1]); fe=pd.read_parquet(D+'nse_prices/full_extra.parquet') ; print(fe.shape, list(fe.columns)[:5])
l=LONG
def ret(S,a,b='2027-01-01'):
    S=[s for s in S]; hv=[s for s in S if s in l]; no=[s for s in S if s not in l]
    f=l[hv].loc[:b].ffill().iloc[-1]; s=l[hv].loc[:a].iloc[-1]; z=(f/s-1)*100
    return z,no
for d in ['2025-12-31','2026-01-01','2026-07-01','2026-10-01','2026-12-01']:
    S=mem_at(d); z,no=ret(S,d); z2=z.dropna(); 
    im=P=idx(); k=im[im.key=='nifty_total_market'].set_index('date').close; ix=(k.iloc[-1]/k.loc[d]-1)*100
    print(d,len(S),'noprice',no[:8],'nan',z.isna().sum(),'median',round(z2.median(),2),'mean',round(z2.mean(),2),'<-25',round((z2<-25).mean()*100,1),'>20',round((z2>=20).mean()*100,1),'beat',round((z2>ix).mean()*100,1),'ix',round(ix,2))
rr,_=ret(r.index,'2026-07-01'); print('todays',rr.median())
ind=r.Industry; print(ind.value_counts().to_string())
