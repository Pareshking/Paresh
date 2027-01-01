"""S360, my own count from the picks alone (not the helper's code): yearly growth of both books; no result used before it was told; the dropped half is the weaker one; kept half filled by rank."""
import pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad/'; O=S+'s360/out/'
p=pd.read_csv(O+'picks.csv',parse_dates=['rank_day','bought_at_close_of']); r=pd.read_csv(O+'results_used.csv',parse_dates=['rank_day','told','result_session','first_close_of','second_close_of'])
px=pd.read_parquet(S+'rel/nse_long_close.parquet').astype(float).ffill()
for b,g in p.groupby('book'):
    days=sorted(g.bought_at_close_of.unique()); v=1.0; cur=[(days[0],1.0)]; line=[]; held={}
    for i,d in enumerate(days):
        q=g[g.bought_at_close_of==d]; w=q.set_index('share').weight; w=w/max(w.sum(),1)
        drift={k:x*px.at[d,k]/held['px'][k] for k,x in held.get('w',{}).items()} if held else {}; tot=sum(drift.values())+held.get('cash',0) if held else 1
        turn=sum(abs(w.get(k,0)-drift.get(k,0)/tot) for k in set(w.index)|set(drift)) if held else w.sum()
        v=v*(tot if held else 1)*(1-turn*0.003 if False else 1); cost=turn*0.003; v*=(1-cost)
        held={'w':dict(w),'px':{k:px.at[d,k] for k in w.index},'cash':1-w.sum()}
        end=days[i+1] if i+1<len(days) else px.index[-1]; seg=px.loc[d:end,list(w.index)]/px.loc[d,list(w.index)]; val=(seg*w).sum(axis=1)+1-w.sum(); line.append(v*val.iloc[:-1] if i+1<len(days) else v*val)
    L=pd.concat(line); 
    def cagr(a,z): x=L.loc[a:z]; x0=L.loc[:a].iloc[-1] if len(L.loc[:a]) else x.iloc[0]; return ((x.iloc[-1]/x0)**(365.25/(x.index[-1]-max(L.index[0],pd.Timestamp(a))).days)-1)*100
    print(f'{b:12s} 2010-18 {cagr("2009-12-31","2018-12-31"):.1f}  2019-26 {cagr("2018-12-31","2026-12-31"):.1f}  all {cagr("2009-12-31","2026-12-31"):.1f}  deepest {100*(L/L.cummax()-1).min():.1f}')
print('results told after the ranking day:',int((r.told.dt.normalize()>r.rank_day).sum()),'of',len(r),'| second close after the ranking day:',int((r.second_close_of>r.rank_day).sum()),'| oldest result used, days',int((r.rank_day-r.told.dt.normalize()).dt.days.max()))
m=r.move_against_index; chk=(r.second_close/r.first_close-1)-r.index_move; print('move as defined, largest gap',float((chk-m).abs().max()))
z=r.groupby('month').apply(lambda x: x[x.dropped.astype(bool)].move_against_index.max()<=x[~x.dropped.astype(bool)].move_against_index.min()+1e-12); print('months in which the dropped half is the weaker one',int(z.sum()),'of',len(z),'| share dropped',round(r.dropped.astype(bool).mean(),3))
