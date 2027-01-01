import pandas as pd,glob,json,os
A='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
for f in sorted(glob.glob(A+'*.parquet')):
    d=pd.read_parquet(f) if 'raw_pack' not in f else pd.read_parquet(f).head(5) if False else pd.read_parquet(f)
    print('##',os.path.basename(f),d.shape,d.index.name,type(d.index).__name__, d.index.min(),d.index.max());print(list(d.columns)[:45]);print(d.tail(2).iloc[:,:12].to_string())
