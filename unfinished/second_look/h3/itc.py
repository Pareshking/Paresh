import sys;sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/audit2/h3')
from lib import *
s=L['ITC' if 'ITC' in L else 'ITC.NS'].dropna();print(s['2025-12-24':'2026-01-09']);print('last252 max',s.tail(252).max(),s.tail(252).idxmax(),s.tail(252).index[0],'one year',s['2026-01-01':].max())
x=r[r.Symbol.astype(str).str.replace('.NS','')=='ITC'] if 'Symbol' in r else r.loc[['ITC']]
print(x.T.to_string()[:1500])
