# Counts the head figures from the three files and the price file alone, without the test's own code.
import pandas as pd, numpy as np; S="/tmp/claude-0/s/023438141657/scratchpad"; O=S+"/s360/out/"
px=pd.read_parquet(S+"/rel/nse_long_close.parquet").ffill(); px.index=pd.DatetimeIndex(px.index)
p=pd.read_csv(O+"picks.csv",parse_dates=["bought_at_close_of"]); u=pd.read_csv(O+"results_used.csv",parse_dates=["rank_day","told","quarter_end","result_session","second_close_of"])
end=pd.Timestamp("2026-11-30"); cut=pd.Timestamp("2018-12-31")
for b,g in p.groupby("book"):
    days=sorted(g.bought_at_close_of.unique())+[end]; v=1.0; at={days[0]:1.0}
    for d,nx in zip(days,days[1:]):
        x=g[g.bought_at_close_of==d]; w=x.weight.to_numpy(); cash=max(1-w.sum(),0); first=px.index[px.index.get_loc(d)+1]
        val=lambda t:cash+(w*(px.loc[t,x.share].to_numpy()/px.loc[d,x.share].to_numpy())).sum()
        v*=(val(first)-x.month_turnover.iloc[0]*.003)*val(nx)/val(first); at[nx]=v
    a=pd.Series(at); yr=lambda s,e:100*((a[e]/a[s])**(365.25/(e-s).days)-1); y=a[[t for t in a.index if t.month==12 or t==end]].pct_change().dropna()
    print(b,"2010-18 %.2f 2019-26 %.2f all %.2f worst %.2f in %d"%(yr(days[0],cut),yr(cut,end),yr(days[0],end),100*y.min(),y.idxmin().year))
k=u[u.move_against_index.notna()].copy(); k["again"]=k.second_close/k.first_close-1-k.index_move
print("widest gap of a move",(k.again-k.move_against_index).abs().max())
k=k.sort_values(["month","again","share"]); k["n"]=k.groupby("month").cumcount(); k["half"]=k.groupby("month")["share"].transform("size")//2
print("months",k.month.nunique(),"dropped shares that differ",int(((k.n<k.half)!=k.dropped).sum()),"of",int(k.dropped.sum()))
late=k.told.dt.hour*60+k.told.dt.minute>=930; print("result used before it was told",int((k.second_close_of>k.rank_day).sum()),"after 15:30 but same day",int((late&(k.result_session==k.told.dt.normalize())).sum()),"older than 6 months",int((k.rank_day>k.quarter_end+pd.offsets.MonthEnd(6)).sum()))
