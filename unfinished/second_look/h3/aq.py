import sys;sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/audit2/h3')
from lib import *
al=pd.read_csv(D+'at_limit.csv')
sy=lambda d:{str(x).replace('.NS','') for x in (d.index if 'Symbol' not in d else d.Symbol)}
for k in ['AQYLON','AEROPLANE','AGIIL','GCSL','RATNAVEER','GRANDOAK','TFCILTD','STYLEBAAZA']:
    a=al[al.symbol==k]; print(k,'750' if k in sy(r) else '','1000' if k in sy(r1) else '','small' if k in sy(rn) else '', 'all' if k in sy(rc) else '',a[['date','side','all_day']].tail(8).values.tolist())
