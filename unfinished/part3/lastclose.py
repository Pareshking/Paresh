"""lastclose.py DAY: the close of DAY in the copy's store beside the exchange's printed close. Apart = the store still holds a later split."""
import sys, pandas as pd
P='/tmp/claude-0/s/023438141657/scratchpad/past'; day=sys.argv[1]; D=pd.Timestamp(day)
s=pd.read_parquet(f'{P}/{day}/serve/screener_prices.parquet').xs('Close',axis=1,level=-1).loc[D].dropna()
c=pd.read_parquet(f'{P}/{day}/data/nse_prices/closes.parquet'); c.index=pd.DatetimeIndex(c.index); c=c.loc[D].dropna()
b=s.index.intersection(c.index); r=(s[b]/c[b]); bad=r[(r-1).abs()>.002].sort_values()
print(day,'shares',len(s),'with a printed close',len(b),'apart',len(bad)); print(' '.join(f'{k}:{v:.3f}' for k,v in bad.items()))
