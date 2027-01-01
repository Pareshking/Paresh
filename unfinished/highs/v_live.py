"""S368 on real closes of 31 December: the live engine on the 750, the Nifty 1000 and every ranked share, without the weekly file, with it, and with highs ten times as high. Which columns differ?"""
import sys,os,json; S='/tmp/claude-0/s/023438141657/scratchpad'; C='/home/user/paresh'; sys.path.insert(0,C); os.chdir(C)
from pathlib import Path
import pandas as pd
from src.engine import pipeline as p
from src.engine.exit_watch import qualified_ranks
from src.loaders import closes_beside as cb
R=pd.read_parquet(f'{S}/rel/rankings.parquet'); st=pd.read_parquet(f'{S}/rel/screener_prices.parquet')
st.index=pd.DatetimeIndex(st.index); g=lambda k:st.xs(k,axis=1,level=1).apply(pd.to_numeric,errors='coerce')['2024-12-01':]; c,v=g('Close'),g('Volume')
file=Path(f'{S}/f2_work/highest_close.json'); ten=Path(f'{S}/f2_work/ten.json'); h=json.loads(file.read_text()); h['shares']={s:[r[0]*10,*r[1:]] for s,r in h['shares'].items()}; ten.write_text(json.dumps(h))
ALL=json.loads(file.read_text())['shares']; own=('ATH','% ATH','At ATH','ATH Source','ATH Date')
for name,m in (('750',[s for s in R.Symbol if s in c]),('every counted share with closes',[s for s in ALL if s in c])):
    info=R[['Symbol','Company Name','Industry','Indices']] if name=='750' else pd.DataFrame({'Symbol':m,'Company Name':m,'Industry':'x','Indices':''}); caps=R.set_index('Symbol')['Market Cap (Cr)']*1e7; out={}
    for k,f in (('without',Path('/nowhere.json')),('with',file),('ten',ten)):
        cb.HIGHEST=f; calc=p.build_engine(c[m],c[m],c[m],c[m],v[m],info,caps); _,d=p.rank_with_weights(calc,[.1,.3,.3,.2,.1],info,caps,c[m]); d=d.set_index('Symbol',drop=False); out[k]=(d,qualified_ranks(d))
    b=out['without']
    for k in ('with','ten'):
        o=out[k]; diff=[x for x in b[0].columns if not b[0][x].equals(o[0][x])]
        print(name,len(b[0]),k,'| order same',list(b[0].index)==list(o[0].index),'| passing list same',o[1].equals(b[1]),len(b[1]),'| columns that differ:',diff,'| unexpected:',[x for x in diff if x not in own])
    o=out['with'][0]; print('  source',o['ATH Source'].str.split(':').str[0].value_counts().to_dict(),'high changed >1%',int(((o['ATH']/b[0]['ATH']-1).abs()>.01).sum()),'at high',int(b[0]['At ATH'].sum()),'->',int(o['At ATH'].sum()))
    if name=='750': o[['ATH','ATH Date','ATH Source','% ATH','CMP']].to_pickle(f'{S}/f2_work/v_750.pkl')
