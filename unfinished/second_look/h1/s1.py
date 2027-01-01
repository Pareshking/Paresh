import pandas as pd,glob,os
F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
for f in sorted(glob.glob(F+'*.parquet')):
    d=pd.read_parquet(f); print('##',os.path.basename(f),d.shape,d.index[:2].tolist(),d.index[-1:].tolist()); print(list(d.columns)[:60]); print(d.tail(2).iloc[:,:8].to_string()[:600])
