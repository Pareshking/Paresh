import sys; S='/tmp/claude-0/s/023438141657/scratchpad'; C=f'{S}/p6a'; sys.path.insert(0,C); W=f'{S}/f2_work'
import pandas as pd, numpy as np
from src.engine import early_history as eh, highest_close as hc
def rd(p):
    d=pd.read_parquet(p).astype('float64'); d.index=pd.DatetimeIndex(d.index).astype('datetime64[ns]'); return d
b,l,e,n,raw=rd(f'{W}/b_adj.parquet'),rd(f'{S}/rel/nse_long_close.parquet'),rd(f'{S}/rel/nse_early_close.parquet'),rd(f'{S}/nse_31dec.parquet'),rd(f'{W}/b_raw.parquet')
st=pd.read_parquet(f'{S}/rel/screener_prices.parquet').xs('Close',axis=1,level=1).apply(pd.to_numeric,errors='coerce'); st.index=pd.DatetimeIndex(st.index).astype('datetime64[ns]')
ranked=list(b.columns); held=[s for s in ranked if s in l.columns and l[s].notna().any()]
close,apart=eh.join_close(e,l); print('apart',[s for s in apart if s in ranked])
for s in apart:
    if s in l.columns: close[s]=l[s].reindex(close.index)
J=pd.Timestamp('2008-01-01'); cols={}; src={}
tail=l.index[l.index>b.index[-1]]
for s in ranked:
    if s in held:
        x=close[s].dropna() if s in close else l[s].dropna(); src[s]='long+early' if s in e.columns else 'long'
        if s not in e.columns or s in apart:
            o=b[s].dropna(); o=o[o.index<J]
            if len(o):
                k=b[s].dropna(); k=k[k.index>=J]; c=k.index.intersection(l[s].dropna().index)
                if len(c): x=pd.concat([o*float(l[s][c[0]]/k[c[0]]),l[s].dropna()]); src[s]='long+own before 2008'
    else:
        x=b[s].dropna(); src[s]='own'
        g=next((q[s] for q in (n,st) if s in q.columns and pd.notna(q[s].iloc[-1])),None)
        if g is not None:
            g=g.dropna(); c=g.index.intersection(x.index)
            if len(c): t=g[g.index>c[-1]]; x=pd.concat([x[:c[-1]],t*float(x[c[-1]]/g[c[-1]])])
    cols[s]=x
missed=pd.read_csv(f'{C}/nse_index_rebuild/live_price_corrections.csv',parse_dates=['ex_date'])
fin=pd.DataFrame(cols).sort_index()
for s in set(missed.company)&set(ranked):
    x=fin[s].dropna(); p=raw[s].dropna(); y=hc.with_corrections(x,p,missed[missed.company==s]); print('correction',s,round(float(y.iloc[0]/x.iloc[0]),4)); fin[s]=y
fin.to_parquet(f'{W}/d_final.parquet'); pd.Series(src).to_json(f'{W}/d_src.json')
print(fin.shape,pd.Series(src).value_counts().to_dict(),fin.index[[0,-1]])
