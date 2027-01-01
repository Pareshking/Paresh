import pandas as pd,numpy as np,json,re
A='/tmp/claude-0/s/023438141657/scratchpad/audit2/'; D=A+'site/data/'; F=A+'files/'
def idx():
    h=pd.read_parquet(D+'nse_indices_history.parquet'); r=pd.read_csv(D+'nse_indices_recent.csv',parse_dates=['date'])
    a=pd.concat([h,r]).drop_duplicates(['date','key'],keep='last')
    return a
def px(f='nse_closes.parquet'):
    c=pd.read_parquet(F+f); c.index=pd.to_datetime(c.index); return c.sort_index()
def members(key='ind_niftytotalmarket_list.csv'):
    return pd.read_csv(D+'indices/'+key)
MH=json.load(open(D+'membership_history.json'))
def mem_at(date,key='nifty_total_market'):
    o=MH['indices'][key]; S=set(o['baseline']['symbols'])
    if date<o['baseline']['date']: return None
    for ch in sorted(o['changes'],key=lambda z:z['date']):
        if ch['date']<=date and ch['date']>o['baseline']['date']: S=(S|set(ch.get('added',[])))-set(ch.get('removed',[]))
    return S
LONG=px('nse_long_close.parquet')
def allpx():
    l=LONG.copy()
    return l
