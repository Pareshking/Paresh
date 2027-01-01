import sys,os,time,pickle
C,out,which=sys.argv[1],sys.argv[2],sys.argv[3]; os.chdir(C); sys.path[:0]=[C,C+'/scripts']
import numpy as np,pandas as pd,logging; logging.disable(30)
import build_rule_past as b
from src.engine import rule_past as rp, backtest_page as bp, backtest_rules as br, index_universe as iu
from src.engine.rank_history import snapshots
weekly=b.weekly; S='/tmp/claude-0/s/023438141657/scratchpad/'
def lists(fills,ends,new,buy,keep,close,cost,size=20,n_l=2000,seed=rp.SEED):
    """rule_past.random_lists with a pool to keep from apart from the pool to buy from"""
    rng,px=np.random.default_rng(seed),close.ffill(); side=cost/1e4/rp.SIDES; made=np.zeros((n_l,len(fills))); own=None; prev=[]
    for k,(a,e) in enumerate(zip(fills,ends)):
        names=[s for s in dict.fromkeys([*buy[k],*keep[k]]) if s in px.columns and px.at[a,s]>0]; at=px.columns.get_indexer(names); may=np.isin(names,list(buy[k])); stay=np.isin(names,list(keep[k]))
        moved=np.nan_to_num(px.loc[e].to_numpy()[at]/px.loc[a].to_numpy()[at]-1); n,order=len(names),rng.random((n_l,len(names)))
        if own is None: kept=np.zeros((n_l,n),bool)
        else:
            still=pd.Index(prev).get_indexer(names); was=np.where(still>=0,own[:,np.maximum(still,0)],False)&stay
            kept=was&(np.where(was,order,2.).argsort(1).argsort(1)<max(0,size-int(new[k])))
        free=np.where(kept|~may,2.,rng.random((n_l,n))).argsort(1).argsort(1); need=(np.minimum(size,(kept|may).sum(1))-kept.sum(1))[:,None]; added=~kept&may&(free<need)
        first=own is None; own,prev=kept|added,names; made[:,k]=(own*moved).sum(1)/size-side*(1 if first else rp.SIDES)*added.sum(1)/size
    return made
close=pd.read_parquet(S+'rel/nse_long_close.parquet'); close.index=pd.DatetimeIndex(close.index); close=close[:'2026-12-31']
cost=float(weekly.CFG['cost_bps']); res={}
from src.loaders import benchmark_store, nse_indices as ni
store=ni.read_compact(); market=store[store['key']==bp.TOTAL_MARKET].set_index('date')['close'].sort_index(); broad=benchmark_store.history(period='max',symbol=b.BENCHMARK_SYMBOL)
for s in (market,broad): s.index=pd.DatetimeIndex(s.index)
for key,start,bench in ((bp.TOTAL_MARKET,b.FIRST,market),(bp.DEFAULT_INDEX,bp.DEFAULT_START,broad)):
    if which not in key: continue
    hist=iu.index_history(key); px=bp.frame_for(close,iu.ever_members(hist),pd.Period(close.index[-1],'M')-1,to_latest=True)
    for early in br.REVIEW_DAYS:
        for rule in ('january','until december'):
            t=time.time()
            run=weekly._run(close,key,bench,start,weekly.LIVE_RULE,cost,early) if rule=='january' else weekly._run(close,key,bench,start,{},cost,early,**br.TO_DECEMBER_EXIT)
            eq,held=weekly._curve(run),rp.books(run); stop=eq.index[-1]; fills=[d for d in sorted(held) if d<stop]; ends=[*fills[1:],stop]
            sig=[px.index[px.index.get_loc(d)-1] for d in fills]; pool={}
            for n,ema in (('buy',50),('keep',200 if rule=='january' else 50)):
                x=snapshots(px,sig,membership=hist,ema_period=ema); x=x[x.in_index&x['rank'].notna()]; g={d:v.symbol.astype(str).tolist() for d,v in x.groupby('date')}; pool[n]=[g.get(s,[]) for s in sig]
            new=[int(held[d]['new'].sum()) for d in fills]
            kept=[(d,s) for k,d in enumerate(fills) for s in held[d].index[~held[d]['new']] if s not in set(pool['keep'][k])]; nb=sum(int((~held[d]['new']).sum()) for d in fills); bought=[(d,s) for k,d in enumerate(fills) for s in held[d].index[held[d]['new']] if s not in set(pool['buy'][k])]
            own=rp.random_lists(fills,ends,new,pool['buy'],close,cost); ours=lists(fills,ends,new,pool['buy'],pool['keep'],close,cost) if rule=='january' else own
            f=close.ffill(); e=rp.on_days(eq,pd.DatetimeIndex([*fills,stop])).to_numpy(); mine=e[1:]/e[:-1]-1
            same=np.array([np.nan_to_num(f.loc[z,held[a].index].to_numpy()/f.loc[a,held[a].index].to_numpy()-1).sum()/20-cost/1e4/2*(1 if k==0 else 2)*new[k]/20 for k,(a,z) in enumerate(zip(fills,ends))])
            res[key,rule,early]=dict(fills=fills,ends=ends,rule=mine,equal=same,site=own,lists=ours,new=new,pool=[len(x) for x in pool['buy']],held=[len(held[d]) for d in fills])
            pickle.dump(res,open(out,'wb')); print(key,rule,early,f"a year {100*bp.a_year(eq):.2f} months {len(fills)} new/month {np.mean(new[1:]):.2f} pool {np.mean([len(x) for x in pool['buy']]):.0f}; kept outside the keep pool {len(kept)} of {nb} {[(str(d.date()),s) for d,s in kept[:4]]}; bought outside {len(bought)} {[(str(d.date()),s) for d,s in bought[:4]]} beats {100*(np.prod(1+ours,1)<np.prod(1+mine)).mean():.1f} of 100 (site's way {100*(np.prod(1+own,1)<np.prod(1+mine)).mean():.1f}) {time.time()-t:.0f}s",flush=True)
