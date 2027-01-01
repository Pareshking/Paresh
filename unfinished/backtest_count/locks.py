"""My own table of days at a price limit, from the exchange's own bars. +-1 closed at the limit, +-2 one price all day at the limit."""
import pandas as pd, numpy as np, csv
S='/tmp/claude-0/s/023438141657/scratchpad/'; R=S+'p6b/'; W=S+'bt_work/'
P=pd.read_pickle(W+'P.pkl'); cols=list(P.columns); pos={c:i for i,c in enumerate(cols)}; days=P.index
rank={s:i for i,s in enumerate(['EQ','BE','RR','IV','BZ','T0','SM','ST','SZ'])}
d=pd.read_parquet(S+'pbuild_work/in/nse_raw_pack.parquet',columns=['date','series','symbol','close','prev_close','high','low','volume','value'])
d['symbol']=d['symbol'].astype(str); d['series']=d['series'].astype(str)
ch=[]
for r in csv.reader(open(R+'data/reference/nse/symbolchange.csv',encoding='latin1')):
    if len(r)<4: continue
    try: ch.append((r[1].strip(),r[2].strip(),pd.to_datetime(r[3].strip(),format='mixed',dayfirst=True)))
    except Exception: pass
ch=pd.DataFrame(ch,columns=['old','new','on']).drop_duplicates()
print(len(ch),ch['on'].min(),ch['on'].max())
bo={k:g.sort_values('on')[['new','on']].values.tolist() for k,g in ch.groupby('old')}
syms=d.groupby('symbol')['date'].agg(['min','max'])
def resolve(s,t,seen=()):
    if s in seen: return s
    for n,on in bo.get(s,[]):
        if on>t: return resolve(n,on-pd.Timedelta(days=1),seen+(s,))
        if on==t: return resolve(n,t,seen+(s,))
    return s
# per symbol: piecewise by change dates
parts=[]
need=set(cols)
for s,(a,b) in syms.iterrows():
    cuts=sorted([a]+[on for n,on in bo.get(s,[]) if a<on<=b])
    for i,c0 in enumerate(cuts):
        end=cuts[i+1] if i+1<len(cuts) else b+pd.Timedelta(days=1)
        last=min(end-pd.Timedelta(days=1),b)
        n=resolve(s,last)
        if n not in need and s in need: n=s
        if n in need: parts.append((s,c0,end,n))
m=pd.DataFrame(parts,columns=['symbol','a','b','col']); print(len(m),'columns covered',m['col'].nunique())
d=d[d['symbol'].isin(set(m['symbol']))].merge(m,on='symbol'); d=d[(d['date']>=d['a'])&(d['date']<d['b'])]
d['rk']=d['series'].map(rank); d['same']=(d['symbol']!=d['col']).astype(int)
d=d.sort_values(['col','date','same','rk']).drop_duplicates(['col','date'])
d.to_pickle(W+'late_bars.pkl')
long_cols=[c for c in cols if P[c].loc['2010':].notna().any()]
print('long columns without bars',[c for c in long_cols if c not in set(d['col'])][:50])
# check against the adjusted closes
x=d.pivot(index='date',columns='col',values='close').reindex(index=days[days>='2008-01-01']); y=P[x.columns].loc['2008-01-01':]
a=x.pct_change(fill_method=None); b=y.pct_change(fill_method=None); bad=((a-b).abs()>.005)&a.notna()&b.notna(); print('days compared',int((a.notna()&b.notna()).sum().sum()),'differ',int(bad.sum().sum()))
print('closes in P without a bar',int((y.notna()&x.isna()).loc[:'2026-12-24'].sum().sum()),'of',int(y.notna().sum().sum()))
