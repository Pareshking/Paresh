"""The repo's own count (scripts/build_closes_beside.highest) on the files of 31 December."""
import sys; S='/tmp/claude-0/s/023438141657/scratchpad'; C=f'{S}/p6a'; sys.path.insert(0,C)
import pandas as pd, time, resource
from pathlib import Path
from scripts import build_closes_beside as b
t=time.time()
long=pd.read_parquet(f'{S}/rel/nse_long_close.parquet'); long.index=pd.DatetimeIndex(long.index)
early=pd.read_parquet(f'{S}/rel/nse_early_close.parquet'); early.index=pd.DatetimeIndex(early.index)
f=b.highest(Path(f'{S}/pbuild_work/in/nse_raw_pack.parquet'),long,Path(f'{S}/pbuild_work/in/bse_daily.parquet'),early)
f.to_pickle(f'{S}/f2_work/a_own.pkl')
print(len(f),int((f.whole&f.sure).sum()),int((~f.whole).sum()),int((f.whole&~f.sure).sum()),round(time.time()-t),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
