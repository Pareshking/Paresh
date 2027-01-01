import json,sys
import pandas as pd
m=json.load(open(sys.argv[1]))
print(type(m), list(m)[:20] if isinstance(m,dict) else len(m))
def show(x,d=0,k=''):
    if d>3: return
    if isinstance(x,dict):
        for a in list(x)[:6]: print('  '*d,a,type(x[a]).__name__, (len(x[a]) if hasattr(x[a],'__len__') else x[a])); show(x[a],d+1)
    elif isinstance(x,list) and x: print('  '*d,'[0]=',str(x[0])[:300])
show(m)
c=pd.read_parquet(sys.argv[2]); print(c.shape,c.index[0],c.index[-1],list(c.columns[:10]))
