"""check3.py DAY: figures of the Market page and the Dashboard counted again from tonight's raw files (the long file, NSE's index file), by own code"""
import json, sys, pandas as pd, numpy as np
S='/tmp/claude-0/s/023438141657/scratchpad/'; A=sys.argv[1]; DAY=pd.Timestamp(A); D=S+'audit2/site/data/'
lc=pd.read_parquet(S+'audit2/files/nse_long_close.parquet').astype(float); lc.index=pd.DatetimeIndex(lc.index); lc=lc.loc[:DAY]
h=json.load(open(D+'membership_history.json')); al={k:v['new_symbol'] for k,v in h['aliases'].items()}
def mem(t,d):
    m=set(t['baseline']['symbols'])
    for c in t['changes']:
        if c['date']<=f'{d:%Y-%m-%d}': m=(m-set(c['removed']))|set(c['added'])
    return sorted({al.get(s,s) for s in m})
I=h['indices']; i=pd.read_parquet(D+'nse_indices_history.parquet'); j=pd.read_csv(D+'nse_indices_recent.csv'); i=pd.concat([i,j[i.columns]]); i['date']=pd.to_datetime(i['date']); i=i[i.date<=DAY].sort_values('date')
ix=lambda k: i[i.key==k].drop_duplicates('date',keep='last').set_index('date')['close']
tm,n5=ix('nifty_total_market'),ix('nifty_500')
m=json.load(open(f'{S}past/out_{A}/market.json'))['data']
def show(what,mine,page): print(f"{'  ' if str(mine)==str(page) else '**'} {what}: mine {mine} | page {page}")
r=tm.iloc[-1]/tm.iloc[-2]-1; show('Total Market, one day',round(r*100,1),m['index']['one_day_pct']); show('four sessions',round((tm.iloc[-1]/tm.iloc[-5]-1)*100,1),m['index']['four_sessions_pct'])
show('below its record',round((tm.iloc[-1]/tm.max()-1)*100,1),m['index']['below_record_pct']); show('record day',str(tm.idxmax().date()),m['index']['record_date']); show('Nifty 500 below its record',round((n5.iloc[-1]/n5.max()-1)*100,1),m['index500']['below']); w=n5[n5.idxmax():]; print('   Nifty 500 lowest since its record', w.idxmin().date(), round((w.min()/n5.max()-1)*100,1),'record',n5.idxmax().date())
M=mem(I['nifty_total_market'],DAY); x=lc[M]; q=x.iloc[-1]/x.iloc[-2]-1; show('rose, fell',[int((q>0).sum()),int((q<0).sum())],[m['moved']['up'],m['moved']['down']])
for n,k in ((200,'200'),(50,'50')):
    e=x.apply(lambda c: c.dropna().ewm(span=n,adjust=False).mean().iloc[-1] if c.notna().sum()>=n else np.nan); show(f'above {n}-day average, %',round((x.iloc[-1]>e)[e.notna()].mean()*100,1),round(m['breadth']['band']['market'][k]['now'],1))
y=x.loc[DAY-pd.DateOffset(years=1):]; old=x.apply(lambda c:c.first_valid_index())<=DAY-pd.Timedelta(days=330)
show('at a one-year high, low (within 0.1%)',[int(((x.iloc[-1]>=y.max()*.999)&old).sum()),int(((x.iloc[-1]<=y.min()*1.001)&old).sum())],m['highs']['now'])
for mo,k in ((1,'1'),(3,'3'),(6,'6'),(12,'12')):
    w=m['windows'][k]; d0=pd.Timestamp(w['since']); z=lc[mem(I['nifty_total_market'],d0)]; z=(z.loc[DAY]/z.loc[d0]-1).dropna()*100; ixr=(tm.loc[DAY]/tm.loc[d0]-1)*100
    show(f'{mo} months from {w["since"]}: index, average, middle, beat, of',[round(ixr,1),round(z.mean(),1),round(z.median(),1),int((z>ixr).sum()),len(z)],[w['index_pct'],w['average_share_pct'],w['middle_share_pct'],w['beat_the_index'],w['of']])
z=lc[mem(I['nifty_total_market'],pd.Timestamp(m['windows']['12']['since']))]; z=(z.loc[DAY]/z.loc[pd.Timestamp(m['windows']['12']['since'])]-1).dropna()*100
show('share with -25% in 12 months: worse, %',round((z<-25).mean()*100),m['mine'].get('worse')); print('   rows of the year', m['year']['rows'][-1]); a=n5[f'{DAY.year}']; p=n5[:f'{DAY.year-1}-12-31'].iloc[-1]; s=pd.concat([pd.Series([p]),a]); print('   year: deepest from a high',round(((s/s.cummax())-1).min()*100,1),'so far',round((a.iloc[-1]/p-1)*100,1), str(s.index[((s/s.cummax())-1).argmin()])[:10])
