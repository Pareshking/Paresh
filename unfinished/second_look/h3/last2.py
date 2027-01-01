import sys;sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/audit2/h3')
from lib import *
import glob
p=glob.glob(D+'**/record_books.json',recursive=True)[0];b=json.load(open(p))
for k in b:
    print(k,{m:(len(v.get('book',[])) if isinstance(v,dict) else v) for m,v in b[k].items()} if isinstance(b[k],dict) else b[k])
for k in b:
    for m in ('2026-10','2026-09'):
        v=b[k].get(m) if isinstance(b[k],dict) else None
        if not v: continue
        df=pd.DataFrame(v['book']);h=[s for s,a in zip(df.Symbol,df.Action) if 'SELL' not in a.upper() and 'EXIT' not in a.upper()]
        col=lambda s: S[s] if s in S else (S[s+'.NS'] if s+'.NS' in S else None)
        a=[(s,round((col(s).loc['2026-10-23']/col(s).loc['2026-10-07']-1)*100,1)) for s in h if col(s) is not None]
        print(k,m,v.get('as_of'),len(h),'fell',sum(x[1]<0 for x in a),'of',len(a),a[:25])
t=pd.read_csv(D+'reference/nse/symbolchange.csv',header=None,encoding='latin1');print(t.head(2).values.tolist())
d=pd.to_datetime(t.iloc[:,-1],errors='coerce',dayfirst=True,format='mixed');m=(d>'2026-01-01')&(d<='2027-01-01');print('codes',m.sum(),'incl 1 Jan 26',((d>='2026-01-01')&(d<='2027-01-01')).sum(), 'unique new',t[m].iloc[:,2].nunique(),'name',t[m].iloc[:,0].nunique())
