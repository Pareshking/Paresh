"""prep.py: 1 January files for both copies: NSE closes (my 31 Dec set + 1 Jan from the published store, which A matched 1,603 of 1,603 with NSE), actions read with each copy's own code, server files."""
import sys, os, json, logging, shutil; logging.disable(50)
S='/tmp/claude-0/s/023438141657/scratchpad/'; C,side=sys.argv[1],sys.argv[2]; os.chdir(C); sys.path.insert(0,C)
import pandas as pd
d=pd.read_parquet(S+'nse_31dec.parquet').astype(float); scr=pd.read_parquet(S+'rel0101/screener_prices.parquet').xs('Close',axis=1,level=-1).astype(float)
late=d.index>pd.Timestamp('2026-12-04')
dead=[k for k in d.columns if d.loc[~late,k].iloc[-10:].isna().all() and d.loc[~late,k].notna().any() and d.loc[late,k].notna().any()]; print('old names blanked after 4 Dec:',dead); d.loc[late,dead]=float('nan')
for k in d.columns:
    if k in scr and d.loc[late,k].isna().all() and d.loc[~late,k].iloc[-10:].notna().any(): d.loc[late,k]=scr[k].reindex(d.index[late])
for k,f,ex in (('BOSCHLTD',20,'2026-12-23'),('CHOICEIN',2,'2026-12-18'),('SBCL',3,'2026-12-24'),('SPAL',5,'2026-12-10'),('KAPSTON',5,'2026-12-10')):
    if k in d: m=late&(d.index<pd.Timestamp(ex)); d.loc[m,k]*=f
J=pd.Timestamp('2027-01-01'); last=d.iloc[-1]; row=scr.loc[J].reindex(d.columns); row[dead]=float('nan'); print('closes on 1 Jan',int(row.notna().sum()),'of',len(d.columns),'median move %.2f%%'%(100*(row/last-1).median()),'moves over 20%:',list((row/last-1).abs().loc[lambda s:s>.2].index))
d.loc[J]=row; d.index.name='date'; d.astype('float32').to_parquet('data/nse_prices/closes.parquet')
from scripts import sync_nse_prices as sy; from src.loaders.nse_bundle import classify_purpose
R=json.load(open('data/reference/nse/corporate_actions_recent.json')); rows=[]
if side=='new': R+=[dict(symbol='SIYSIL',series='EQ',exDate='21-Aug-2026',subject=t,faceVal='2') for t in ('Scheme Of Arrangement - Bonus Ncrps 4:1','Scheme Of Arrangement - Bonus Ncrps 3:1')]
for r in R:
    x=classify_purpose(r['subject']); rows.append(dict(symbol=r['symbol'],series=r['series'],kind=x['kind'],ex_date=pd.to_datetime(r['exDate'],format='%d-%b-%Y'),purpose=r['subject'],price_factor=x['price_factor'],face_value=float(r['faceVal'] or 'nan')))
a=pd.read_parquet('data/nse_prices/actions.parquet'); n=sy.keep_actions(pd.DataFrame(rows),set(d.columns)); o=sy.refreshed(a,n); o['ex_date']=pd.to_datetime(o.ex_date).astype('datetime64[us]'); o.to_parquet('data/nse_prices/actions.parquet'); print(side,'actions',len(a),'->',len(o),o.kind.value_counts().to_dict())
if side=='old':
    W=S+'s402_work/srv/'; shutil.copy(S+'rel0101/screener_prices.parquet',W)
    l=pd.read_parquet(S+'rel/nse_long_close.parquet'); n=l.index.name; r=l.iloc[[-1]].copy(); r.index=[J]
    for k in r.columns:
        if k in scr and scr.at[J,k]==scr.at[J,k]: r[k]=scr.at[J,k]
    o=pd.concat([l,r.astype(l.dtypes.to_dict())]); o.columns=l.columns; o.index.name=n; o.to_parquet(W+'nse_long_close.parquet'); print('long',o.shape,o.index[-1])
    for f in ('nse_long_value.parquet','nse_long_report.json'): shutil.copy(S+'rel/'+f,W)
    shutil.copy(S+'rel0101/rankings.parquet',W)
