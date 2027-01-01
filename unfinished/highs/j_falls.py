import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
T=pd.read_pickle(f'{W}/g_table.pkl'); Z=pd.read_pickle(f'{W}/g_full.pkl'); O=pd.read_pickle(f'{W}/i_screen.pkl'); J=pd.Timestamp('2008-01-01')
Q=T.join(O); C=Q[Q['diff'].abs()>1]
ok=C.scr_near.abs()<=.06
print('changed',len(C),'Screener near the day within 6%',int(ok.sum()),C.assign(ok=ok).groupby('list').ok.agg(['sum','size']).to_dict('index'))
n=C[~ok].copy()
def falls(s):
    z=Z[s]; m=z/z.shift(1); nf=T.at[s,'nse_first']; lim=J if not T.at[s,'source'].startswith('long+early') else pd.Timestamp('1900-01-01')
    m=m[(m.index>T.at[s,'new_day'])&((m.index<lim)|(m.index<=nf))]; m=m[(m<.82)|(m>1.3)]; return [(str(k.date()),round(float(v),3)) for k,v in m.items()][:8]
n['f']=[falls(s) for s in n.index]
print(n[['list','old','old_day','new','new_day','diff','source','nse_first','scr_first','scr_high','scr_near','printed','bse','vol','f']].sort_values(['list','new_day']).round(3).to_string())
