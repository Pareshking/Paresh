import pandas as pd
W='/tmp/claude-0/s/023438141657/scratchpad/f2_work'; T=pd.read_pickle(f'{W}/g_table.pkl'); K=pd.read_pickle(f'{W}/k_steps.pkl')
for s in T.index[(T['diff'].abs()>1)&(T['list']!='750')]:
    x=[e for e in K.get(s,[]) if pd.Timestamp(e[0])>=min(T.at[s,'new_day'],T.at[s,'old_day'] if T.at[s,'old_day']==T.at[s,'old_day'] else T.at[s,'new_day'])-pd.Timedelta(days=10)]
    if x: print(T.at[s,'list'][:7],s,'old',round(T.at[s,'old'],1),str(T.at[s,'old_day'])[:10],'new',round(T.at[s,'new'],1),str(T.at[s,'new_day'])[:10],T.at[s,'source'],x[-6:])
print(T[(T['diff']<-1)][['list','old','old_day','new','new_day','diff','source','nse_first']].to_string())
v=pd.read_parquet(f'{W}/b_verdicts.parquet')
for s,a,b in (('WALCHANNAG','2008-01-01','2008-06-01'),('TIL','2024-01-01','2024-12-31'),('KRISHNAGVK','2005-01-01','2006-01-01'),('ASTRAMICRO','2005-01-01','2006-12-31'),('GABRIEL','2005-01-01','2006-12-31')):
    print(v[(v.symbol==s)&(v.date>=a)&(v.date<=b)].to_string())
a=pd.read_parquet(f'{W}/b_actions.parquet'); print(a[(a.symbol=='WALCHANNAG')&(a.ex_date<'2009')][['ex_date','purpose','kind','price_factor','source']].to_string()); print(a[(a.symbol=='TIL')&(a.ex_date>'2023')][['ex_date','purpose','kind','price_factor']].to_string())
