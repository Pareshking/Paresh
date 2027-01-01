from base import *
sp=pd.read_parquet(F+'screener_prices.parquet'); sp.index=pd.to_datetime(sp.index); Z=sp.xs('Close',axis=1,level=1).combine_first(LONG)
S1=set(pd.read_parquet(F+'rankings.parquet').Symbol); al={'HEG':'HEGAM','ICICIPRULI':'ICICILIFE'}
S0=mem_at('2026-01-01'); left=[s for s in S0 if al.get(s,s) not in S1]
for nm,src in (('long',LONG),('scr',Z)):
    a=((src[left].ffill().iloc[-1]/src.loc['2026-01-01',left]-1)*100).sort_values(); print(nm,a.median(),(a<0).sum(),a.notna().sum()); print(a.iloc[44:56].round(1).to_dict())
    for k in ('nifty_smallcap_250','nifty_microcap_250'):
        S=sorted(mem_at('2026-01-01',k)); b=((src[S].ffill().iloc[-1]/src.loc['2026-01-01',S]-1)*100).dropna(); print('  ',k,round(b.median(),2),(b>0).sum(),len(b))
print(LONG.loc['2025-12-20':'2026-01-10','RELINFRA'], LONG['RELINFRA'].dropna().tail(3))
print([s for s in left if LONG[s].last_valid_index()<pd.Timestamp('2026-12-20')],{s:str(LONG[s].last_valid_index().date()) for s in left if LONG[s].last_valid_index()<pd.Timestamp('2026-12-20')})
# year by year small vs middle
P=idx().pivot(index='date',columns='key',values='close')
for k in ('nifty_smallcap_250','nifty_50','nifty_500'):
    o=[]
    for y in range(2017,2027):
        d0=P[k].loc[:f'{y-1}-12-31'].dropna().index[-1]; d1=P[k].loc[:f'{y}-12-31'].dropna().index[-1]; S=[s for s in mem_at(str(d0.date()),k) if s in LONG]; a=((LONG[S].loc[:d1].ffill(limit=250).iloc[-1]/LONG[S].loc[:d0].ffill(limit=10).iloc[-1]-1)*100).dropna(); ix=(P[k][d1]/P[k][d0]-1)*100; o.append((y,len(a),round(a.median()-ix,1)))
    print(k,o, 'median gap',np.median([x[2] for x in o]))
