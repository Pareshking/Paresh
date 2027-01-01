import pandas as pd,glob,os
for f in sorted(glob.glob('/tmp/claude-0/s/023438141657/scratchpad/audit2/files/*')):
    print('==',os.path.basename(f),os.path.getsize(f))
    if f.endswith('.parquet'):
        try:
            d=pd.read_parquet(f); print(d.shape); print(list(d.columns)[:40]); print(d.index[:2].tolist(), d.index[-2:].tolist())
        except Exception as e: print(e)
