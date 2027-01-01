import pandas as pd
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('date','>=',pd.Timestamp('2026-12-15'))])
print(raw.groupby(['date','mkt']).size().unstack())
import glob
for f in glob.glob(A+'/cache4/*.parquet'):
    d=pd.read_parquet(f); print(f,d.shape,d.index[-1], 'ANGELONE' in d)
c=pd.read_parquet(A+'/files/nse_closes.parquet'); print(c['ANGELONE'].loc['2026-02-20':'2026-03-05'], c.attrs)
