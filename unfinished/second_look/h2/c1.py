from base import *
exec(open('b10.py').read().split("S=sorted(mem_at('2026-01-01'))")[0].split("exec(open",1)[1].split('\n',1)[1])
S=[s for s in sorted(mem_at('2026-01-01')) if lab(s)=='Textiles']; 
for d in ('2026-12-31','2027-01-01'):
    a=((Z.loc[:d,S].ffill().iloc[-1]/Z.loc['2026-01-01',S]-1)*100).sort_values(); print(d,a.median(),a.round(1).to_dict())
d=(LONG.iloc[-1]/LONG.iloc[-2]-1)*100; print(d[S].round(1).to_dict())
# largest one day moves
R=pd.read_parquet(F+'rankings.parquet').Symbol; print(d[R].sort_values().tail(6).round(1).to_dict(), d[R].sort_values().head(6).round(1).to_dict())
