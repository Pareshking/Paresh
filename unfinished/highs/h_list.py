import pandas as pd; W='/tmp/claude-0/s/023438141657/scratchpad/f2_work'
T=pd.read_pickle(f'{W}/g_table.pkl'); q=T[(T['list']=='750')&(T['diff'].abs()>.1)].sort_values('diff'); print(q[['old','old_day','new','new_day','diff','nse_high','cmp','first','listed','bse_first','scr_high','repo_high','repo_certain','whole','sure']].round(2).to_string())
