import json,pandas as pd,sys
S='/tmp/claude-0/s/023438141657/scratchpad/'; sys.path.insert(0,S+'wpast')
r=json.load(open(S+'past/2026-04-08/cut_report.json'))
for k,v in r['files'][-1]['late'].items(): print(k,v)
from src.loaders import nse_identity
ch=nse_identity.symbol_changes(__import__('pathlib').Path(S+'wpast/data/reference/nse/symbolchange.csv'))
print(ch[ch.old.isin(['TATAMOTORS','TMCV','TMPV'])|ch.new.isin(['TATAMOTORS','TMCV','TMPV'])])
s=pd.read_parquet(S+'past/2026-04-08/serve/screener_prices.parquet').xs('Close',axis=1,level=-1)
t=pd.read_parquet(S+'audit2/files/screener_prices.parquet').xs('Close',axis=1,level=-1)
print(s.index[-5:], len(s), s.loc['2025-01-10':].shape)
w=s.loc['2025-01-08':]
ms=[x for x in pd.read_csv(S+'past/2026-04-08/data/indices/ind_niftytotalmarket_list.csv').Symbol]
n=w[ms].notna().sum().sort_values(); print(n.head(40).to_string())
p=w[ms].pct_change(fill_method=None).abs()
big=p.stack(); big=big[big>.25]; print(big.to_string())
