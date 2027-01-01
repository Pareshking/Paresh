import pandas as pd,json
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
raw=pd.read_parquet(A+'/files/nse_raw_pack.parquet',filters=[('symbol','in',['CRAFTSMAN','LAURUSLABS','SONACOMS','ABDL']),('date','>=',pd.Timestamp('2025-12-01'))]); raw=raw[raw.mkt=='N']
sp=pd.read_parquet(A+'/files/screener_prices.parquet'); lv=pd.read_parquet(A+'/files/nse_long_value.parquet')
for t,m in (('CRAFTSMAN','2026-05'),('LAURUSLABS','2026-06'),('SONACOMS','2026-04'),('ABDL','2026-12')):
    x=raw[raw.symbol==t].set_index('date').sort_index().loc[m]; print(t,m,'series',x.series.unique(),'n',len(x),'dups',x.index.duplicated().sum())
    v=x.value/1e7; cv=(x.close*x.volume)/1e7; s=sp[t].loc[m]; w=(s.Close*s.Volume)/1e7; l=lv[t].loc[m]/1e7
    print('  raw value med',round(v.median(),2),'close*vol',round(cv.median(),2),'screener close*vol',round(w.median(),2),len(w),'long value',round(l.median(),2),len(l))
    if t=='CRAFTSMAN': print(pd.concat({'raw':v[~v.index.duplicated()],'long':l,'scr':w},axis=1).round(1).to_string())
    f=('t/'+t+'.json'); D=json.load(open(f))['DATA'][t]; print('  page',[z for z in D['tr'] if z[0]==m],D['use'])
