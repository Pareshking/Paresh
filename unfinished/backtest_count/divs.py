# own count: each dividend's rupees from the text of NSE's action, over the raw close before; raw day's change v the long file's
import pandas as pd,numpy as np,re
S='/tmp/claude-0/s/023438141657/scratchpad/'; W=S+'bt_work/'
a=pd.read_parquet(S+'p6b/data/nse_prices/actions.parquet'); a=a[a.purpose.str.contains('div',case=False,na=False)].copy()
def amt(t):
    x=[float(v) for v in re.findall(r'(?:Rs\.?|Re\.?|Rupees?)\s*\.?\s*(\d+(?:\.\d+)?)',t,flags=re.I)]; return sum(x) if not re.search(r'split|bonus|face value',t,re.I) else np.nan
a['amt']=a.purpose.map(amt); a=a.dropna(subset=['amt']); a=a[a.amt>0]; a['ex_date']=pd.to_datetime(a.ex_date); g=a.groupby(['symbol','ex_date']).amt.sum().reset_index()
L=pd.read_parquet(S+'rel/nse_long_close.parquet'); L.index=pd.DatetimeIndex(L.index)
l=pd.read_pickle(W+'late_bars.pkl')[['date','symbol','col','close','prev_close','value']].sort_values('value').drop_duplicates(['date','symbol'],keep='last'); l['date']=pd.to_datetime(l.date)
m=g.merge(l,left_on=['symbol','ex_date'],right_on=['symbol','date']).drop_duplicates(['symbol','ex_date']); m['y']=m.amt/m.prev_close; m=m[m.y>=.05]
out=[]
for r in m.itertuples():
    if r.col not in L.columns: continue
    s=L[r.col].dropna(); 
    if r.ex_date not in s.index: continue
    i=s.index.get_loc(r.ex_date)
    if i==0: continue
    out.append((r.symbol,str(r.ex_date.date()),round(100*r.y,1),round(100*(r.close/r.prev_close-1),2),round(100*(s.iloc[i]/s.iloc[i-1]-1),2)))
o=pd.DataFrame(out,columns=['s','d','y','raw','long']); o['gap']=(o.long-o.raw).round(2)
b=o[o.y>=10]; sm=o[(o.y<10)]; print('10% or more',len(b),'taken out (gap>1)',(b.gap>1).sum()); print(b[b.gap<=1].to_string()); print('5 to 10%',len(sm),'taken out',(sm.gap>1).sum()); print(sm[sm.gap>1].to_string()); print(b.sort_values('d').tail(6).to_string())
