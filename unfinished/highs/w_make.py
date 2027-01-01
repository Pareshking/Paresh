"""The weekly file as the job would write it on 31 December, from this branch."""
import sys; S='/tmp/claude-0/s/023438141657/scratchpad'; C='/home/user/paresh'; sys.path.insert(0,C)
import pandas as pd, time
from pathlib import Path
from scripts import build_closes_beside as b
t=time.time(); long=pd.read_parquet(f'{S}/rel/nse_long_close.parquet'); long.index=pd.DatetimeIndex(long.index)
early=pd.read_parquet(f'{S}/rel/nse_early_close.parquet'); early.index=pd.DatetimeIndex(early.index)
f=b.highest(Path(f'{S}/pbuild_work/in/nse_raw_pack.parquet'),long,Path(f'{S}/pbuild_work/in/bse_daily.parquet'),early)
b.write_highest(f,long.index[-1],Path(f'{S}/f2_work/highest_close.json')); f.to_pickle(f'{S}/f2_work/w_new.pkl'); print(len(f),round(time.time()-t),'s')
