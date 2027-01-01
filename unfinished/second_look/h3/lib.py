import pandas as pd,numpy as np,json,re
A='/tmp/claude-0/s/023438141657/scratchpad/audit2/';F=A+'files/';D=A+'site/data/'
c=pd.read_parquet(F+'nse_closes.parquet'); L=pd.read_parquet(F+'nse_long_close.parquet')
sp=pd.read_parquet(F+'screener_prices.parquet'); S=sp.xs('Close',axis=1,level=1)
r=pd.read_parquet(F+'rankings.parquet');r1=pd.read_parquet(F+'rankings_1000.parquet');rc=pd.read_parquet(F+'rankings_combined.parquet');rn=pd.read_parquet(F+'rankings_nano.parquet')
T=c.index[-1]
