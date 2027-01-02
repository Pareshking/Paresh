"""Second read: the ranking on a check evening with the two-year NSE file as it then stood (cut at the month's lock) against the same with the file of the lock after."""
import sys; W="/tmp/claude-0/s/023438141657/scratchpad/x_onefile"; sys.path[:0]=[W]
import pandas as pd, numpy as np, json
from src.core import config
from src.engine import pipeline, systems
from src.engine.membership import members_on
from src.loaders import nse_prices as npx, price_source as ps
from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
from scripts.canonical_parity_check import adjust_ohlc, load_events, rebalance_calendar
D="/tmp/claude-0/s/023438141657/scratchpad/audit2/files_new/"
store=pd.read_parquet(D+"screener_prices.parquet"); store.index=pd.DatetimeIndex(store.index)
full={"closes":pd.read_parquet(D+"nse_closes.parquet").astype(float)}
full["closes"].index=pd.DatetimeIndex(full["closes"].index)
full["actions"]=pd.read_parquet(W+"/data/nse_prices/actions.parquet"); full["notes"]=json.load(open(W+"/data/nse_prices/notes.json"))
days=full["closes"].index
def mid(names,cut):
    c=full["closes"].loc[:cut]; npx.load=lambda *a,**k:{"closes":c,"actions":full["actions"],"notes":full["notes"],"of":None}
    return npx.middle_close(names)
def rank(names,signal,middle):
    src=ps.ranking_frames(store.loc[:signal],names,middle.loc[:signal])
    fr,ap=adjust_ohlc({"adj_close":src.adj_close,"close":src.close,"high":src.close,"low":src.close},load_events())
    tot=sum(DEFAULT_LOOKBACK_WEIGHTS); info=pd.DataFrame({"Symbol":names}); nc=pd.Series(dtype=float)
    calc=pipeline.build_engine(fr["adj_close"],None,None,fr["close"],src.volume,info,nc,corporate_actions=ap)
    _,t=pipeline.rank_with_weights(calc,[w/tot for w in DEFAULT_LOOKBACK_WEIGHTS],info,nc,fr["close"])
    return t,src
if __name__=="__main__":
    for sysn in sys.argv[2].split(","):
        for m in sys.argv[1].split(","):
            own=days[days.to_period("M")==pd.Period(m)]; signal=own[-2]; lock=own[0]
            mem=systems.membership_for(sysn); names=sorted(members_on(mem,rebalance_calendar.member_day(signal).date(),canonical=True) or ())
            if not names: print(sysn,m,"no list"); continue
            a,sa=rank(names,signal,mid(names,lock)); b,sb=rank(names,signal,mid(names,signal)); c,sc=rank(names,signal,mid(names,days[-1]))
            R=[x.set_index("Symbol")["Rank"] if "Rank" in x else pd.Series(range(1,len(x)+1),index=x["Symbol"]) for x in (a,b,c)]
            d=(R[0]-R[2]).dropna(); big=d[d.abs()>=3].sort_values(key=abs,ascending=False)
            top=[set(r.nsmallest(20).index) for r in R]; top90=[set(r.nsmallest(90).index) for r in R]
            print(sysn,m,f"{signal:%d %b} lock {lock:%d %b} n={len(names)} moved {(d!=0).sum()} by3+ {len(big)}; top20 out/in {sorted(top[0]-top[2])}/{sorted(top[2]-top[0])}; top90 {sorted(top90[0]-top90[2])}/{sorted(top90[2]-top90[0])};", {s:(int(R[0][s]),int(R[1][s]),int(R[2][s])) for s in big.index[:5]},flush=True)
