import pandas as pd,json,glob
S='/tmp/claude-0/s/023438141657/scratchpad/'
for n in ('audit2/files_new/nse_long_close.parquet','cmp/download/nse_long_close.parquet','audit2/files_new/nse_early_close.parquet','audit2/files_new/nse_long_value.parquet','audit2/files_new/nse_early_value.parquet'):
    d=pd.read_parquet(S+n); print(n,d.shape,d.index[:2].tolist() if len(d.index) else '',d.index[-1],list(d.columns[:5]),d.dtypes.iloc[0]); print(d.iloc[:2,:4])
t=pd.read_parquet(S+'audit2/files_new/own_test_tables.parquet'); print(t.shape,t.columns.tolist()); print(t.head()); 
print(json.load(open(S+'audit2/files_new/nse_early_report.json')))
