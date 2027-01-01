"""Raw bars of each company-day, my own: NSE before 2008 from nse_early_full, after from the raw pack (best series)."""
import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad/'; W=S+'bt_work/'
f=pd.read_parquet(W+'dl/nse_early_full.parquet',columns=['date','company','symbol','series','open','high','low','close','volume','value','exchange','bse_value','adj_close','gap_days','market_share'])
f['symbol']=f['symbol'].astype(str)
f.to_pickle(W+'early_bars.pkl')
print(f['exchange'].value_counts(), f['series'].value_counts().head(12))
f=f.sort_values(['company','date']); f['mv']=f.groupby('company',observed=True)['adj_close'].pct_change(fill_method=None)*100
f['up']=(f['close']==f['high'])&(f['mv']>1.5); f['dn']=(f['close']==f['low'])&(f['mv']<-1.5)
for s in ('up','dn'):
    g=f[f[s]].copy(); g['per']=pd.cut(g['date'],pd.to_datetime(['1997-01-01','1998-07-01','1999-01-01','1999-07-01','2000-01-15','2000-07-01','2001-01-01','2001-07-02','2002-01-01','2003-01-01','2005-01-01','2008-01-01']).tolist())
    g['b']=g['mv'].abs().round(1)
    for p,x in g.groupby('per',observed=True): print(s,str(p)[:40],len(x),x['b'].value_counts().head(14).to_dict())
