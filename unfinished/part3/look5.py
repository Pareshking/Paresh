import pandas as pd, sys
S='/tmp/claude-0/s/023438141657/scratchpad/'; sys.path.insert(0,S+'wpast')
from src.loaders import nse_identity
ch=nse_identity.symbol_changes(__import__('pathlib').Path(S+'wpast/data/reference/nse/symbolchange.csv'))
c=pd.read_parquet(S+'audit2/files/nse_long_close.parquet'); n=pd.read_parquet(S+'audit2/files/nse_closes.parquet'); s=pd.read_parquet(S+'audit2/files/screener_prices.parquet').xs('Close',axis=1,level=-1)
l=ch[(ch.date>'2024-06-04')&(ch.old!=ch.new)]
for r in l.itertuples():
    f=lambda d,x: '-' if x not in d else str(d[x].last_valid_index())[:10]
    o=[f(d,r.old) for d in (c,n,s)]; w=[f(d,r.new) for d in (c,n,s)]
    if any(x>='2026-12-20' for x in o if x!='-') : print(r.date.date(),r.old,r.new,o,w)
