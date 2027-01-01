"""large.py DAY: how many of the 750 stock pages would call the day 'a large move' or 'a very large move' (the rule of stock_words.py: the part of the year's days that were smaller)"""
import sys, pandas as pd
P='/tmp/claude-0/s/023438141657/scratchpad/past/'; d=sys.argv[1]
s=pd.read_parquet(f'{P}{d}/serve/screener_prices.parquet').xs('Close',axis=1,level=-1)
m=[x for x in pd.read_csv(f'{P}{d}/data/indices/ind_niftytotalmarket_list.csv')['Symbol'] if x in s]
r=s[m].pct_change(fill_method=None).iloc[-252:].abs(); last=r.iloc[-1]; part=(r.iloc[:-1]<last).sum()/r.iloc[:-1].notna().sum()*100
ok=r.iloc[:-1].notna().sum()>=100
print(d,'of',int(ok.sum()),'shares: calm',int((part[ok]<20).sum()),'nothing unusual',int(((part[ok]>=20)&(part[ok]<80)).sum()),'large',int(((part[ok]>=80)&(part[ok]<97)).sum()),'very large',int((part[ok]>=97).sum()))
