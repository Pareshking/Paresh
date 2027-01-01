import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
T=pd.read_pickle(f'{W}/g_table.pkl'); Z=pd.read_pickle(f'{W}/g_full.pkl'); raw=pd.read_parquet(f'{W}/b_raw.parquet').astype(float); raw.index=pd.DatetimeIndex(raw.index).astype('datetime64[ns]')
vol=pd.read_parquet(f'{W}/b_vol.parquet').astype(float); vol.index=pd.DatetimeIndex(vol.index).astype('datetime64[ns]')
d=pd.read_parquet(f'{W}/e_bse.parquet'); d['date']=d['date'].astype('datetime64[ns]'); codes=pd.read_pickle(f'{W}/e_codes.pkl'); by={c:g.set_index('date')['close'] for c,g in d.groupby('code')}
A=pd.read_pickle(f'{W}/f_scr.pkl'); out={}
for s,r in T.iterrows():
    z=Z[s]; i=z.index.get_loc(r.new_day); h=r.new; b=z.iloc[max(0,i-5):i]; a=z.iloc[i+1:i+6]
    sp=min(h/b.median() if len(b) else 9,h/a.median() if len(a) else 9) if len(b) or len(a) else np.nan
    m=(z/z.shift(1)); after=m[m.index>r.new_day]; fall=after[after<.62]; rise=after[after>1.6]
    pr=raw[s].get(r.new_day,np.nan); c=[k for k in ((codes.at[s,'fam'] if s in codes.index and isinstance(codes.at[s,'fam'],list) else [])) if k in by and k>=500000]; bp=next((by[k].get(r.new_day,np.nan) for k in c),np.nan)
    gap=pd.Series(z.index,index=z.index).diff().dt.days; g=gap[(gap>45)&(gap.index>r.new_day)]
    out[s]=dict(spike=sp,falls=[(str(k.date()),round(float(v),3)) for k,v in fall.items()],rises=[(str(k.date()),round(float(v),2)) for k,v in rise.items()],printed=pr,bse=bp,bse_vs=bp/pr-1 if pr==pr and bp==bp else np.nan,vol=vol[s].get(r.new_day,np.nan),scr_vs=r.scr_high/h-1,gaps=[(str(k.date()),int(v)) for k,v in g.items()][:4],scr_near=float((A[s][r.new_day-pd.Timedelta(days=10):r.new_day+pd.Timedelta(days=10)].max() if len(A[s]) else np.nan)/h-1))
O=pd.DataFrame.from_dict(out,orient='index'); O.to_pickle(f'{W}/i_screen.pkl'); Q=T.join(O)
pd.set_option('display.width',250)
c=['list','old','new','new_day','diff','printed','bse','vol','spike','scr_vs','scr_near','falls','rises','gaps']
print('A. falls of 38% or more in a day after the high, not explained'); print(Q[Q.falls.map(len)>0][c].round(3).to_string())
print('B. spikes'); print(Q[(Q.spike>1.25)][c].round(3).to_string())
