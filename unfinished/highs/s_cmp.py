import pandas as pd; W='/tmp/claude-0/s/023438141657/scratchpad/f2_work'
J=pd.read_pickle(f'{W}/r_pages.pkl'); print(J.loc[['ITC','ABFRL','PTC','SUZLON','HCC'],['ev','evw','new_pages_high','new_high']])
K=J[J.new_pages_high.notna()].copy(); K['d']=K.new_pages_high/K.new_high-1; print('held by the weekly file and ranked',len(K),K.groupby('list').size().to_dict()); b=K[K.d.abs()>.001]; print('counted differently >0.1%:',len(b)); print(b[['list','new_pages_high','new_pages_day','new_high','new_day','exchange','reason','d','new_pages_certain','certain']].sort_values('d').to_string())
print(J[J.ev.isna()].groupby('list').size().to_dict(),'not shown;  of them held by weekly file',int((J.ev.isna()&J.new_pages_high.notna()).sum()))
print('certain: mine',J.groupby('list').certain.sum().to_dict(),'repo',J.groupby('list').new_pages_certain.apply(lambda x:(x==True).sum()).to_dict())
c=J[J.diff_pct.abs()>1]; print('changed and not shown on new pages',c.ev.isna().groupby(c['list']).sum().to_dict())
