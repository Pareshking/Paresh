import pandas as pd, numpy as np; W='/tmp/claude-0/s/023438141657/scratchpad/f2_work'
T=pd.read_pickle(f'{W}/o_table.pkl'); A=pd.read_pickle(f'{W}/f_scr.pkl'); full=pd.read_pickle(f'{W}/n_full.pkl'); pd.set_option('display.width',300)
T['scr_first']=[A[s].index[0] if len(A[s]) else pd.NaT for s in T.index]; T['r']=T.screener_2000_high/T.new_high-1
c=['list','old_high','new_high','new_day','exchange','screener_2000_high','screener_day','r','first_close','nse_first','whole','sure','certain','rests_on_inferred_split','actions_after_old_day']
print('A. Screener since 2000 higher than the new one by over 2%'); print(T[T.r>.02].sort_values('r',ascending=False)[c].to_string())
B=T[(T.r<-.08)&(T.new_day>=T.scr_first)]; print('B. new one over 8% above, though Screener covers the day',len(B)); print(B.sort_values('r')[c].to_string())
def near(s,n=6):
    x=full[s]['x']; i=x.index.get_loc(T.at[s,'new_day']); return [round(float(z),1) for z in x.iloc[max(0,i-n):i+n+1]]
for s in ('RAMCOSYS','ITDC','HUBTOWN','MOREPENLAB','WALCHANNAG','NITCO','MMTC','ALOKINDS','63MOONS'): print(s,near(s))
def sp(s):
    x=full[s]['x']; i=x.index.get_loc(T.at[s,'new_day']); b,a=x.iloc[max(0,i-5):i],x.iloc[i+1:i+6]; h=T.at[s,'new_high']; return min(h/b.median() if len(b) else 9,h/a.median() if len(a) else 9)
T['spike']=[sp(s) for s in T.index]; print('C. high over 20% above both sides'); print(T[T.spike>1.2][c+['spike']].to_string())
