import sys; S='/tmp/claude-0/s/023438141657/scratchpad'; C=f'{S}/p6a'; sys.path.insert(0,C); W=f'{S}/f2_work'
import os; os.chdir(C); import pandas as pd, numpy as np
from types import SimpleNamespace as NS
import src.engine.pipeline
from src.newlook.figures import screener as scr
from src.loaders import closes_beside, nse_long
T=pd.read_pickle(f'{W}/o_table.pkl'); own=pd.read_pickle(f'{W}/a_own.pkl'); day=pd.Timestamp('2026-12-31')
long=pd.read_parquet(f'{S}/rel/nse_long_close.parquet'); long.index=pd.DatetimeIndex(long.index)
st=pd.read_parquet(f'{S}/rel/screener_prices.parquet').xs('Close',axis=1,level=1).apply(pd.to_numeric,errors='coerce'); st.index=pd.DatetimeIndex(st.index)
nse_long.load_columns=lambda c,*a,**k: long[[x for x in dict.fromkeys(c) if x in long.columns]].astype(float)
lists={k:NS(ranking=pd.read_parquet(f'{S}/rel/{f}.parquet')) for k,f in (('a','rankings'),('b','rankings_1000'),('c','rankings_nano'))}
q=pd.read_csv(f'{C}/data/reference/nse/equity_l.csv',keep_default_na=False); q.columns=[c.strip() for c in q.columns]
sh=NS(nse=pd.DataFrame({'first':pd.to_datetime(q['DATE OF LISTING'],format='mixed',dayfirst=True).values},index=q['SYMBOL'].str.strip()))
for nm,held in (('with the weekly file',(day,own[['high','day','since','whole','sure','last']])),('without it (today)',None)):
    closes_beside.highest=lambda d,path=None,held=held: held
    o=scr.highest(lists,st,sh,day); D=pd.DataFrame.from_dict(o,orient='index'); D['ev']=pd.to_numeric(D['ev'],errors='coerce'); J=T.join(D); J['dv']=J.ev/J.new_high-1
    if held: J.to_pickle(f'{W}/r_pages.pkl')
    print('==',nm); print(J.assign(shown=J.ev.notna(),certain_there=J.ev.notna()&J.evw.isna(),differs=J.dv.abs()>.01).groupby('list')[['shown','certain_there','differs']].sum().to_string())
    b=J[J.dv.abs()>.01]; print(b[['list','ev','evd','evw','new_high','new_day','exchange','reason','certain','dv']].sort_values('dv').to_string() if held else len(b))
