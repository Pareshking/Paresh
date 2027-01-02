from base import *
from src.engine import backtest_page as bp
b=Base('new'); now,_=bp.industry_map(b.c,bp.index_file_industries()); hist=bp.industry_history(b.c,bp.index_file_industries(),now)
sec=eh.sectors(b.lists,b.c,now); import collections
print(type(hist), list(hist.items())[:2] if isinstance(hist,dict) else hist)
un=[c for c in b.c if str(now.get(c,'Unlabelled')).startswith('Unlab')]; un2=[c for c in b.c if str(sec.get(c,'Unlabelled')).startswith('Unlab')]; print(len(b.c),'without label now',len(un),'with the labels of the time',len(un2))
for y in (1999,2000,2003,2006,2010,2015,2020,2026):
    i=b.ends(f'{y}-01-01')[0]; m=b.M[i]; n=m.sum(); print(y,n,'labelled today %d'%sum(1 for j in np.nonzero(m)[0] if b.c[j] not in un),'with time %d'%sum(1 for j in np.nonzero(m)[0] if b.c[j] not in un2), collections.Counter(sec[b.c[j]] for j in np.nonzero(m)[0]).most_common(6))
print(collections.Counter(sec.values()).most_common(40))
cl=pd.read_csv(R+'/data/reference/nse_classification.csv'); print(cl.head(2).to_string())
