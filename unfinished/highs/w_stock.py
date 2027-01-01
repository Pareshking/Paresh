import pandas as pd, pyarrow.parquet as pq; S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
import glob; f=glob.glob(f'{S}/rel/nse_long_close*')[0]; sc=pq.ParquetFile(f).schema_arrow.names; print(f,len(sc),sc[:3],sc[-2:])
T=pd.read_pickle(f'{W}/v_table.pkl'); L=pd.read_parquet(f); 
if 'close' in L.columns: m=L.groupby('symbol')['close'].max()
else: m=L.select_dtypes('number').max()
m=m.astype(float)
T['stock']=m.reindex(T.index); x=T.dropna(subset=['stock']); d=(x.stock/x.new_high-1)*100
for l,g in d.groupby(x['list']): print(l,'in long file',len(g),'differs >1%',int((g.abs()>1).sum()),'lower',int((g<-1).sum()),'higher',int((g>1).sum()))
y=x.assign(d=d)[d.abs()>1]; y=y[y['list']=='750'].sort_values('d'); print(y[['stock','new_high','new_day','exchange','d']].to_string())
