import sys;sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/audit2/h3')
from lib import *
t=pd.read_csv(D+'reference/nse/symbolchange.csv',header=None,encoding='latin1',skiprows=1,names=['n','o','w','d']);t['d']=pd.to_datetime(t.d,format='mixed',dayfirst=True)
m=t[(t.d>='2026-01-01')&(t.d<='2027-01-01')].copy();m=m.apply(lambda c:c.str.strip() if c.dtype==object else c)
cs=set(map(str,c.columns))|{x.replace('.NS','') for x in map(str,S.columns)}
m['inc']=m.w.isin(cs)
raw=pd.read_parquet(F+'nse_raw_pack.parquet',columns=None);print(raw.columns.tolist()[:12])
sc=[x for x in raw.columns if 'ymbol' in x.lower()][:1]
if sc:
    last=set(raw[sc[0]].astype(str));m['raw']=m.w.isin(last)
print('all',len(m),'in closes',m.inc.sum(),'in raw',m.get('raw',pd.Series(dtype=bool)).sum(), 'distinct names of those in closes',m[m.inc].w.nunique())
print(m.sort_values('d')[['n','o','w','d','inc']].to_string(max_colwidth=34))
print('=====')
debt=m.w.str.contains(r'\d',regex=True)|m.n.str.contains('ETF|Mutual|MUTUAL|Government|Municipal',regex=True)|(m.o==m.w)
q=m[~debt].copy()
for ser in (['EQ','BE','BZ'],['SM','ST','SZ'],):
    s=set(raw[(raw.date.astype(str)>='2026-11-15')&raw.series.isin(ser)].symbol.astype(str));q['/'.join(ser)]=q.w.isin(s)
print('companies',len(q),'distinct',q.w.nunique());print(q.iloc[:,-2:].sum());print('without any row',q[~q.iloc[:,-1]&~q.iloc[:,-2]].w.tolist())
d=json.load(open('/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/fig_data.json'))
def w(o,p=''):
    if isinstance(o,dict):
        if 'SEQUENT' in o: yield p,o
        for k,v in o.items(): yield from w(v,p+'.'+k)
for p,o in w(d): print(p,len(o),'of companies in map',q.o.isin(o).sum(),'missing',q[~q.o.isin(o)].o.tolist())
