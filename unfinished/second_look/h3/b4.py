from lib import *
at=pd.read_csv(D+'at_limit.csv');z=at[(at.date=='2027-01-01')&(at.side=='L')]
print(z.to_string())
for s in z.symbol: 
    if s in set(r.Symbol): print('750',s)
    if s in set(r1.Symbol): print('1000',s)
print(rn[rn['Company Name'].str.contains('BLS|EVON|Evon',case=False)][['Symbol','Company Name','CMP','Market Cap (Cr)']])
rd=pd.read_pickle('raw_dec.pkl'); print(rd[rd.symbol.isin(['EVONILE'])].tail(6)); print(rd.date.max())
for s in ['EVONILE','ELCIDIN']: print(S[s].dropna().tail(12), S[s].dropna().index[0], s in L)
ah=pd.read_parquet(D+'at_limit_history.parquet'); print(ah.tail(3), ah.shape); print(ah[ah.symbol=='RATNAVEER'] if 'symbol' in ah else ah.columns); print(at[at.symbol=='RATNAVEER'])
