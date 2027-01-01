from lib import *
q=pd.read_pickle('scr.pkl'); j=json.load(open('fig_screener.json'))['DATA']
for l in ('tm','n1000','small'):
    i=[x[0] for x in j['lists'][l]]; t=q.loc[i]; s=pd.to_numeric(t.sales);p=pd.to_numeric(t.profit)
    print(l,len(t),'no sales',s.isna().sum(),'no profit',p.isna().sum(),'why none',(p.isna()&t.profit_why.isna()).sum(),t.profit_why.value_counts().to_dict(),'sales20&profit20',((s>=20)&(p>=20)).sum())
ui=json.load(open('ui1_small.json')) if __import__('os').path.exists('ui1_small.json') else None
print(bool(ui))
# marks
from collections import Counter
t=q.loc[[x[0] for x in j['lists']['tm']]]; print(Counter(re.sub(r'\d+(\.\d+)?%','N%',re.sub(r'20\d\d-\d\d-\d\d','D',m)) for ms in t.marks for m in ms)); print((t.marks.map(len)>0).sum())
print(t[t.stuck!=0][['n','stuck']])
# price in times under15 in finance / flags
tm=pd.to_numeric(t.times); u=t[(tm<15)&t.times_why.isna()]; print(len(u),(u.sec=='Finance').sum(),(u.marks.map(len)>0).sum())
