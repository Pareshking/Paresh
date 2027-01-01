import pandas as pd
F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
H={'rankings':'ABDL ANANDRATHI ATHERENERG CRAFTSMAN DIVISLAB GLAND GLENMARK GREAVESCOT KOTAKBANK LAURUSLABS MBAPL PGIL PVRINOX SAILIFE SANSERA SHYAMMETL SIGMAADV SONACOMS THELEELA WELSPUNLIV'.split(),
'rankings_1000':'SSWL SETL FILATEX MBAPL THELEELA KRISHANA LAURUSLABS GLENMARK ATHERENERG GREAVESCOT DIVISLAB GLAND SIGMAADV ANANDRATHI SONACOMS ABDL CRAFTSMAN SANSERA WELSPUNLIV SAILIFE'.split(),
'rankings_nano':'SYNCOMF FINEORG APLLTD MENONBE EIMCOELECO SANATHAN AJAXENGG BAFNAPH NINSYS ARYAMAN FREDUN NRL PANACHE CORONA SUNRAKSHAK KOVAI MANAKSTEEL ALIVUS KABRAEXTRU SHUKRAMED'.split()}
for k,h in H.items():
    r=pd.read_parquet(F+k+'.parquet').sort_values('Composite Rank'); 
    print(k,len(r),r['Short History'].sum(),r['Data Gap'].notna().sum(),r['Data Gap'].astype(str).value_counts().to_dict())
    ok=(r['Above 50 EMA']==True)&(r['% High']>=-20); print('pass',ok.sum())
    q=r[ok|r.Symbol.isin(h)].reset_index(drop=True); q['pl']=q.index+1; qs=q.set_index('Symbol')
    print({x:int(qs.pl[x]) for x in h}); print([(s,i+1,hi) for i,(s,hi) in enumerate(zip(q.Symbol[:36],q['% High'])) if s not in h])
r=pd.read_parquet(F+'rankings.parquet'); print((r['% High']<=-20).sum(), r['% High'].notna().sum(), (r['% High']==0).sum(), (r['% High']>-.001).sum(), r['% High'].median()); print(r['12M Return'].describe())
