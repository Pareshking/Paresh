from lib import *
t=open('data.txt').read().split('\n')
i=[k for k,x in enumerate(t) if x.startswith('Share\tDay\tWhat')][0]
rows=[]
for x in t[i+1:]:
    p=x.split('\t')
    if len(p)<5: break
    rows.append(p)
d=pd.DataFrame(rows,columns=['n','day','what','ex','our']); d['date']=pd.to_datetime(d.day,format='%d %b %Y')
num=lambda s: float(s.replace('−','-').replace('%','').replace('+','').replace(',',''))
d['ex']=d.ex.map(num);d['our']=d.our.map(num)
print(len(d),d.what.str.contains('split off').sum(),d.what.value_counts())
names={}
for R in (rn,r1,r):
    for s,n in zip(R.Symbol,R['Company Name']): names[s]=n
print('last year unique',d[d.date>'2026-01-01'].n.nunique(), len(d[d.date>'2026-01-01']))
i=[k for k,x in enumerate(t) if x.startswith('Day\tShare\tMove')][0]
q=[x.split('\t') for x in t[i+1:i+60] if x.count('\t')==4]
q=pd.DataFrame(q,columns=['day','n','mv','like','now']); print(len(q),q.like.value_counts(),q.now.value_counts())
d.to_pickle('d212.pkl')
# recompute the days on which exchange raw change != our change (S), ranked shares
raw=pd.read_parquet(F+'nse_raw_pack.parquet',filters=[('date','>=',pd.Timestamp('2024-09-25')),('mkt','==','N')],columns=['date','series','symbol','close','prev_close'])
raw.to_pickle('raw24.pkl'); print(len(raw),raw.series.value_counts().head(10))
