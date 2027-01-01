import pandas as pd
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
m=pd.read_csv(D+'nse_market_caps.csv').set_index('Symbol').MarketCap/1e7
mc=pd.read_csv(D+'indices/ind_niftymicrocap250_list.csv').Symbol; n1=pd.read_csv(D+'indices/ind_nifty1000_list.csv').Symbol; n750=pd.read_csv(D+'indices/ind_niftytotalmarket_list.csv').Symbol
nano=pd.read_csv(D+'indices/ind_nanocap_list.csv'); print(nano.shape,list(nano.columns)); print(open(D+'indices/ind_ultra_nano_band.csv').read(300)); 
q=m.reindex(mc); print('micro250 cap',q.describe().round(0).to_dict(), q.isna().sum())
q=m.reindex([s for s in n1 if s not in set(n750)]); print('n1000-750',q.describe().round(0).to_dict(), q.isna().sum(), len(q))
L=['SYNCOMF','FINEORG','APLLTD','MENONBE','EIMCOELECO','SANATHAN','AJAXENGG','BAFNAPH','NINSYS','AFSL','FREDUN','NRL','PANACHE','CORONA','SUNRAKSHAK','KOVAI','ALIVUS','KABRAEXTRU','MANAKSTEEL','SHUKRAMED']
r=pd.read_parquet(F+'rankings_nano.parquet').set_index('Symbol')
print(r[r['Composite Rank']<=40][['Company Name','Market Cap (Cr)','CMP','% High','Above 50 EMA','Rank','Composite Rank','52W High','Volume']].to_string())
