import pandas as pd
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'
x=pd.read_pickle('ser750.pkl'); b=pd.read_csv(D+'benchmarks.csv',parse_dates=['date']).set_index('date').nifty500
for a,e in [('2026-10-30','2026-11-30'),('2026-11-02','2026-11-30'),('2026-11-30','2026-12-31'),('2026-12-01','2026-12-31'),('2026-11-02','2026-12-31'),('2026-11-02','2027-01-01')]: print(a,e,'list(before costs) %.4f'%(x[e]/x[a]-1),'n500 %.6f'%(b[e]/b[a]-1))
