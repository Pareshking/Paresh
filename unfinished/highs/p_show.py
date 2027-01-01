import pandas as pd; W='/tmp/claude-0/s/023438141657/scratchpad/f2_work'
T=pd.read_pickle(f'{W}/o_table.pkl'); pd.set_option('display.width',300)
c=['list','old_high','old_day','new_high','new_day','exchange','diff_pct','below_old','below_new','reason','certain','whole','sure','screener_2000_high','new_pages_high','new_pages_certain']
q=T[(T['list']=='750')&(T.diff_pct.abs()>1)].sort_values('reason'); print(q[c[1:]].to_string())
print('=== largest'); q=T[T.diff_pct.abs()>1].copy(); q['a']=q.diff_pct.abs(); print(q.sort_values('a',ascending=False).head(45)[c+['actions_after_old_day']].to_string())
