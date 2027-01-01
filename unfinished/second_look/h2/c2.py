from base import *
c=LONG
for s in ['RELIANCE','LT','HDFCBANK','TCS','HINDUNILVR','BHARTIARTL','SUNPHARMA','ULTRACEMCO','ADANIPORTS','TITAN','M&M','HAL','DLF','KPRMILL','ETERNAL','ADANIPOWER','SOLARINDS','JSWSTEEL']: print(s, round((c[s].loc['2026-12-31']/c[s].loc['2025-12-31']-1)*100,1),end='; ')
r=pd.read_parquet(F+'rankings.parquet').set_index('Symbol'); cl=pd.read_csv(D+'reference/nse_classification.csv').set_index('Symbol')
m=r.join(cl,how='left',rsuffix='_c'); print(); x=m[m['Industry_c']=='Construction']; print(len(x), x[x.Industry!='Construction'][['Company Name','Industry','Sector','Industry_c','Basic_Industry']].to_string())
