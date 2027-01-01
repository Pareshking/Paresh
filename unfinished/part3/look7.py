import pandas as pd, pyarrow.parquet as pq
for p in ('/tmp/claude-0/s/023438141657/scratchpad/past/cache_2026-04-08/rankings.parquet','/tmp/claude-0/s/023438141657/scratchpad/audit2/cache1/rankings.parquet'):
    try:
        t=pq.read_table(p); m={k:v[:300] for k,v in (t.schema.metadata or {}).items() if k!=b'pandas' and k!=b'ARROW:schema'}; print(p,m); d=t.to_pandas(); print(d.attrs if len(str(d.attrs))<2000 else list(d.attrs)); print(list(d.columns)); print(d.iloc[:3].T.to_string())
    except Exception as e: print(p,repr(e))
    break
