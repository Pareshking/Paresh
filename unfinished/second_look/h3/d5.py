from lib import *
for R in (rn,r1,r):
    print(R[R['Company Name'].str.contains('Camlin|EL CID|Federal|PTC India|Jagran|Hindware|Genus Power|Vedanta Ltd|Tourism Fin|Ratnaveer',case=False)][['Symbol','Company Name','Composite Rank','Rank','CMP','% High']].to_string())
for s in ['CAMLINFINE','CFS','PTC','JAGRAN','FMGOETZE','BOSCHLTD','ITC','TMPV','TMCV','IDEA']:
    print(s, s in c, s in L, s in S)
a=pd.read_parquet(D+'nse_prices/actions.parquet'); a['ex_date']=pd.to_datetime(a.ex_date)
print(a[a.symbol.str.contains('CAMLIN|HINDWARE|SHEETAL|STYLAM|MONARCH')&((a.ex_date>'2026-11-01')|a.ex_date.isna())].to_string())
raw=pd.read_pickle('raw24.pkl'); 
for s in ['CAMLINFINE']: print(raw[(raw.symbol==s)&(raw.date>='2026-12-14')].to_string()); print(c[s].tail(12) if s in c else '', L[s].tail(12) if s in L else '', S[s].tail(12) if s in S else '')
print(a[(a.ex_date>'2027-01-01')&a.kind.isin(['split','bonus','rights','demerger'])].to_string())
