import pandas as pd,glob,os
for f in sorted(glob.glob('files/*.parquet')+glob.glob('site/data/*.parquet')):
    d=pd.read_parquet(f); print('##',f,d.shape); print(d.dtypes.to_string()[:500] if d.shape[1]<30 else list(d.columns[:5])); print(d.tail(2).to_string()[:500])
for f in sorted(glob.glob('site/data/*.csv')):
    d=pd.read_csv(f,low_memory=False); print('##',f,d.shape,list(d.columns)[:14]); print(d.tail(1).to_string(header=False)[:250])
