"""Own closes of all ranked shares from August 1997 to 31 Dec 2026 with the repo's own rules (nse_prices.adjusted_close), raw rows only."""
import sys, json, glob, time, resource; S='/tmp/claude-0/s/023438141657/scratchpad'; C=f'{S}/p6a'; sys.path.insert(0,C)
import os; os.chdir(C)
import numpy as np, pandas as pd
import src.engine.pipeline
from scripts import build_nse_long_prices as b
from src.loaders import nse_adjusted as na, nse_prices as npx, nse_history as nh, nse_bundle as nb
from src.loaders.nse_backfill import api_actions
from src.loaders.nse_identity import auto_renames
from nse_index_rebuild.pre2010 import build_prices as bp
t=time.time(); W=f'{S}/f2_work'; I=f'{S}/pbuild_work/in'
ranked=set()
for f in ('rankings','rankings_1000','rankings_nano'): ranked|=set(pd.read_parquet(f'{S}/rel/{f}.parquet')['Symbol'])
notes=json.loads((npx.DIR/'notes.json').read_text())
import pyarrow.parquet as pq
names=set(pd.read_parquet(f'{I}/nse_raw_pack.parquet',columns=['symbol'])['symbol'].dropna().unique())
enames=set(pd.read_parquet(f'{W}/dl/nse_early_raw.parquet',columns=['symbol'])['symbol'].dropna().unique())
ren={**auto_renames(names|enames),**(notes.get('renames') or {})}
keep,raw=b.with_renames(ranked,ren); print('keep',len(keep),'raw',len(raw))
p=pd.read_parquet(f'{I}/nse_raw_pack.parquet',filters=[('symbol','in',sorted(raw)),('series','in',list(na.PRICE_SERIES))]); p['date']=pd.to_datetime(p['date'])
from src.loaders.nse_bundle import with_full_extra
p,added=with_full_extra(p); p=p[p['symbol'].isin(raw)]; print('rows',len(p),'extra',added,round(time.time()-t))
w=na.wide(p); del p
w={k:w[k] for k in ('close','volume')}
for k in w: w[k].index=pd.DatetimeIndex(w[k].index)
copies=na.copied_sessions(w['close'],w['volume']); print('copies dropped',len(copies))
late=w['close'].drop(index=copies.index); vol=w['volume'].drop(index=copies.index); del w
e=pd.read_parquet(f'{W}/dl/nse_early_raw.parquet',columns=['symbol','series','close','volume','date'],filters=[('symbol','in',sorted(raw)),('series','in',sorted(bp.SERIES))]); e['date']=pd.to_datetime(e['date'])
e=e[(e['date']>='1997-08-01')&(e['date']<'2008-01-01')]
e=bp.busiest_line(e,{s:s for s in raw}); print('early rows',len(e),e['company'].nunique())
ew=e.pivot(index='date',columns='company',values='close').astype(float); ev=e.pivot(index='date',columns='company',values='volume').astype(float); del e
cols=sorted(set(late.columns)|set(ew.columns))
close=pd.concat([ew.reindex(columns=cols),late.reindex(columns=cols)]).sort_index(); vol=pd.concat([ev.reindex(columns=cols),vol.reindex(columns=cols)]).sort_index()
acts=pd.read_parquet(f'{I}/nse_actions_pack.parquet',filters=[('symbol','in',sorted(raw))])
rows=[]
for f in sorted(glob.glob(f'{I}/lists/*.json')): rows+=json.load(open(f,encoding='utf-8'))
L=api_actions(rows); old=pd.read_csv(f'{C}/nse_index_rebuild/pre2010/nse_actions_1995_2007.csv')
O=pd.DataFrame({'exDate':pd.to_datetime(old['ex_date']).dt.strftime('%d-%b-%Y'),'symbol':old['symbol'],'subject':old['subject'],'faceVal':old['face_value'],'series':'EQ','comp':''})
O=api_actions(O.to_dict('records')); print('old list',len(O),O['kind'].value_counts().to_dict())
a=nh.merge_actions(acts,[L,O]); 
try:
    from scripts.nse_history_audit import read_actions
    from src.loaders import nse_history
except Exception as x: print(x)
a,n=b.with_tejhq(a); a=a[a['symbol'].isin(raw)]; print('actions',len(a),'tejhq',n,round(time.time()-t))
import src.loaders.nse_identity as ni
adj,rep=npx.adjusted_close(close,a,keep,notes=notes)
f,v=npx._action_factors(close,npx.on_trading_symbol(na.basis_actions(a),close,ren)); v.to_parquet(f'{W}/b_verdicts.parquet')
land=rep['renames_landed']; rawj=npx.join_landed(close,land)
adj.to_parquet(f'{W}/b_adj.parquet'); rawj.reindex(columns=[c for c in adj.columns if c in rawj.columns]).to_parquet(f'{W}/b_raw.parquet'); npx.join_landed(vol,land).reindex(columns=[c for c in adj.columns]).to_parquet(f'{W}/b_vol.parquet')
json.dump({k:rep[k] for k in rep},open(f'{W}/b_report.json','w'),default=str,indent=1)
a.to_parquet(f'{W}/b_actions.parquet')
print(adj.shape,rep['unpriced'],rep['renames_not_joined'],round(time.time()-t),'s peak GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
