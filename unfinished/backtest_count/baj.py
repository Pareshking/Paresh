import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
j=C.index('BAJAJ-AUTO'); m=pd.Series(M[:,j],D); print('member changes',m[m!=m.shift()].to_dict())
x=P['BAJAJ-AUTO']; print(x.loc['2008-03-10':'2008-06-05'].dropna().round(1).to_dict())
E0=pd.read_parquet(S+'rel/nse_early_close.parquet'); L0=pd.read_parquet(S+'rel/nse_long_close.parquet'); print(E0['BAJAJ-AUTO'].dropna().index[[0,-1]],L0['BAJAJ-AUTO'].dropna().index[[0,-1]])
for c in ('BAJAJHLDNG','BAJAJFINSV','BAJAJAUTO'): print(c,c in E0, c in L0)
