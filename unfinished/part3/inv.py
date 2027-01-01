import pandas as pd, json, sys, re
from pathlib import Path
R=Path(sys.argv[1])
def dates(s):
    s=s.dropna().astype(str)
    m=s[s.str.match(r'^(19|20)\d\d-\d\d(-\d\d)?')]
    if len(m)>0.3*max(len(s),1) and len(m): return m.min()[:10],m.max()[:10],len(m),len(s)
for p in sorted(R.rglob('*')):
    if p.is_dir(): continue
    rel=p.relative_to(R)
    try:
        if p.suffix=='.csv': d=pd.read_csv(p,low_memory=False)
        elif p.suffix=='.parquet': d=pd.read_parquet(p)
        elif p.suffix in('.json','.jsonl'):
            t=p.read_text(); ds=re.findall(r'(?:19|20)\d\d-\d\d-\d\d',t)
            if p.suffix=='.json':
                j=json.loads(t); k=list(j)[:14] if isinstance(j,dict) else f'list {len(j)}'
            else: k='jsonl'
            print(f'{rel} | {len(t)} | {k} | {min(ds) if ds else None}..{max(ds) if ds else None}'); continue
        else: print(rel,'?'); continue
        o=[]
        if isinstance(d.index,pd.DatetimeIndex): o.append(f'INDEX {d.index.min():%F}..{d.index.max():%F}')
        for c in d.columns[:40]:
            if str(d[c].dtype).startswith('datetime'): o.append(f'{c}:{d[c].min():%F}..{d[c].max():%F}')
            elif not pd.api.types.is_numeric_dtype(d[c]):
                r=dates(d[c])
                if r: o.append(f'{c}:{r[0]}..{r[1]}({r[2]}/{r[3]})')
        print(f'{rel} | {d.shape} | {[str(c)[:40] for c in d.columns[:16]]} | {o}')
    except Exception as e: print(rel,'ERR',e)
