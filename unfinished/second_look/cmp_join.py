import sys,time; sys.path.insert(0,'.')
import pandas as pd, importlib.util
F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
from src.newlook.lib import past_prices as new
sp=importlib.util.spec_from_file_location('old','/tmp/claude-0/s/023438141657/scratchpad/audit2/past_prices_old.py'); old=importlib.util.module_from_spec(sp); sp.loader.exec_module(old)
long=pd.read_parquet(F+'nse_long_close.parquet'); long.index=pd.to_datetime(long.index)
own=pd.read_parquet(F+'screener_prices.parquet'); print(own.columns[:3].tolist(), own.columns.nlevels)
lv=[l for l in range(own.columns.nlevels) if 'Close' in own.columns.get_level_values(l) or 'close' in own.columns.get_level_values(l)]
own=own.xs('Close' if 'Close' in own.columns.get_level_values(lv[0]) else 'close',axis=1,level=lv[0]) if lv else own
own=own[[c for c in own.columns if c in long.columns]].tail(560)
at=own.index[-1]-pd.DateOffset(months=14)
t=time.time(); a=old.join(long,own,at); t1=time.time(); b=new.join(long,own,at); t2=time.time(); c=new.join(long,own); t3=time.time(); new.on_ours(c,own); t4=time.time()
print('s',round(t1-t,2),round(t2-t1,2),'base',round(t3-t2,2),'ours',round(t4-t3,2)); print(a.shape,b.shape); d=(a/b-1).abs(); print('largest difference',float(d.max().max()),'nan same',bool((a.isna()==b.isna()).all().all()))
