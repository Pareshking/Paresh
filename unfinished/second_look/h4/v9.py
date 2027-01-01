import pandas as pd
a=pd.read_parquet('../files/nse_actions_pack.parquet')
for s in ['CUB','KAPSTON','PASHUPATI','RMDRIP','BOSCHLTD','EFCIL','VEDL','GUJENERGY']:
    x=a[(a.symbol==s)&a.purpose.astype(str).str.upper().str.contains('BONUS|SPLT|DEMERG')]
    print(s, x[['ex_date','purpose','ratio_new','ratio_held','price_factor']].tail(3).values.tolist())
for f in ['nse_closes','screener_prices','nse_long_close','nse_raw_pack']:
    d=pd.read_parquet(f'../files/{f}.parquet'); print(f,d.shape,list(d.columns)[:6],d.index.name)
    if 'EFCIL' in d.columns: print(d['EFCIL'].dropna().iloc[[0,-1]])
    elif 'symbol' in d.columns:
        x=d[d.symbol=='EFCIL']; print(x.head(1).to_string(),x.tail(1).to_string())
