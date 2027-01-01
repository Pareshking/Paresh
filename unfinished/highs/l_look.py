import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
raw=pd.read_parquet(f'{W}/b_raw.parquet').astype(float); raw.index=pd.DatetimeIndex(raw.index); d=pd.read_parquet(f'{W}/e_bse.parquet'); codes=pd.read_pickle(f'{W}/e_codes.pkl'); A=pd.read_pickle(f'{W}/f_scr.pkl'); Z=pd.read_pickle(f'{W}/g_full.pkl')
def look(s,day,n=4):
    c=codes.at[s,'code']; b=d[d.code==c].set_index('date'); t=pd.DataFrame({'nse':raw[s],'bse':b['close'],'bsh':b['shares'],'scr':A[s],'own':Z[s]}).sort_index(); i=t.index.searchsorted(pd.Timestamp(day)); print(s,c); print(t.iloc[max(0,i-n):i+n].to_string())
for s,day in (('PANACHE','2026-12-07'),('TANFACIND','2026-12-09'),('HAWKINCOOK','2025-07-18'),('MMWL','2023-09-08'),('GRANDOAK','2026-04-20'),('AURUM','2020-12-24'),('TIL','2024-05-13'),('RAJRILTD','2013-03-04'),('SYNCOMF','2013-08-19'),('ANDHRAPAP','2001-01-03')): look(s,day)
