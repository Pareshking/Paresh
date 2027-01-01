import pandas as pd, numpy as np, json; S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
T=pd.read_pickle(f'{W}/o_table.pkl'); J=pd.read_pickle(f'{W}/r_pages.pkl'); full=pd.read_pickle(f'{W}/n_full.pkl')
T['new_pages_shows']=J['ev']; T['new_pages_note']=J['evw']
e=pd.read_parquet(f'{W}/dl/nse_early_raw.parquet',columns=['symbol','series','close','date'],filters=[('series','in',['EQ','BE','BZ','AE'])]); e['date']=pd.to_datetime(e['date'])
p=pd.read_parquet(f'{S}/pbuild_work/in/nse_raw_pack.parquet',columns=['symbol','series','close'],filters=[('series','in',['EQ','BE','BZ'])]); m1=e[e.date>='1997-08-01'].groupby('symbol')['close'].max(); m2=p.groupby('symbol')['close'].max()
print('old tickers not joined:'); 
for s,t in T.ticker_refused[T.ticker_refused!=''].items():
    o=t.split('->')[0]; h=max(m1.get(o,0),m2.get(o,0)); hit=h>T.at[s,'new_high']; 
    if hit: T.at[s,'certain']=False; T.at[s,'note']='old ticker '+o+' not joined; it printed up to %.2f'%h
    print('  ',T.at[s,'list'],t,'| printed max',h,'new high',T.at[s,'new_high'],'-> higher' if hit else '')
T['note']=T.get('note',pd.Series(index=T.index,dtype=object)).fillna('')
T.loc[(T.screener_2000_high>T.new_high*1.02)&~T.actions_after_old_day.str.contains('demerger|dividend'),'note']+=' Screener since 2000 has a higher one: '+T.screener_2000_high.astype(str)
T.loc[(T.screener_2000_high>T.new_high*1.02)&~T.actions_after_old_day.str.contains('demerger|dividend'),'certain']=False
same=(T.old_day==T.new_day)&(T.diff_pct.abs()>1)&~T.reason.isin(['demerger','large dividend','rights issue','preference shares Rs 70 no list holds']); print('same day, other level, no action:',T[same][['list','old_high','new_high','new_day','reason']]); T.loc[same,'reason']='same day, old list at another level'
for s,n in (('WALCHANNAG','split and bonus of 25 Feb 2008 not read by the parser; taken out by hand'),('TIL','rights 28:10 of 2024 (factor 0.2791) refused by the rule\'s floor; taken out by hand'),('AURUM','payout of Rs 974 on 23 Dec 2020 taken out: factor 0.0124; the user has that question (S375)')): T.at[s,'note']+=' '+n
sp=['WALCHANNAG']
ch=T[T.diff_pct.abs()>1]; print(len(ch)); ct=pd.crosstab(ch.reason,ch['list'],margins=True); print(ct.to_string()); print(pd.crosstab(ch.certain,ch['list'],margins=True)); print(pd.crosstab([ch.reason,ch.certain],ch['list'][ch['list']!='Nifty 1000 only']))
big=(T.below_new-T.below_old).abs()>10; print('distance below the high moves by over 10 points',T[big].groupby('list').size().to_dict()); print('within 5% of the high: old',T[T.below_old>=-5].groupby('list').size().to_dict(),'new',T[T.below_new>=-5].groupby('list').size().to_dict(), 'flips',int(((T.below_old>=-5)!=(T.below_new>=-5)).sum()))
cols=['list','old_high','old_day','new_high','new_day','exchange','diff_pct','below_old','below_new','reason','actions_after_old_day','certain','whole','sure','rests_on_inferred_split','note','screener_2000_high','screener_day','new_pages_high','new_pages_shows','new_pages_certain','close','first_close','nse_first','listed']
T=T.sort_values(['list','reason','diff_pct']); 
for c in ('old_day','new_day','screener_day','first_close','nse_first','listed'): T[c]=pd.to_datetime(T[c]).dt.strftime('%Y-%m-%d')
T[T.diff_pct.abs()>1][cols].to_csv(f'{W}/highs.csv'); T[cols].to_csv(f'{W}/highs_all.csv'); T.to_pickle(f'{W}/v_table.pkl'); print('certain all',T.groupby('list').certain.agg(['sum','size']).to_dict('index'))
