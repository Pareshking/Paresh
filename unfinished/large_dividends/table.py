import sys,os,json,re
import numpy as np,pandas as pd
C='/tmp/claude-0/s/023438141657/scratchpad/p7_work/'; W=C+'out/'; os.chdir(C+'new31'); sys.path.insert(0,'.')
from src.loaders import nse_adjusted as na
pd.set_option('display.width',240,'display.max_rows',300)
act=pd.read_parquet('data/nse_prices/actions.parquet'); dv=na._dividends(act); cl=pd.read_parquet('data/nse_prices/closes.parquet')
Y0=pd.Timestamp('2025-12-31'); END=pd.Timestamp('2026-12-31')
L=[('750','rankings'),('1000','rankings_1000'),('nano','rankings_nano')]; R={(t,k):pd.read_parquet(W+f'{t}__{n}.parquet').set_index('Symbol') for t in ('f4off','f4p10','f4p05','f4p03') for k,n in L}
def app(t,k):
    o=[x for x in json.load(open(W+f'{t}__notes_{k}.json'))['notes'] if x.startswith('Payouts')]; return re.findall(r'(\S+) (\d{4}-\d\d-\d\d)',o[0].split('closes: ')[1]) if o else []
rows=[]
for k,_ in L:
    b=R['f4off',k]
    for t in ('f4p10','f4p05','f4p03'):
        n=R[t,k]; A={}
        for s,d in app(t,k):
            if pd.Timestamp(d)>Y0: A.setdefault(s,[]).append(d)
        mv=b.Rank-n.Rank.reindex(b.index); oth=mv.drop([s for s in A if s in mv.index])
        late=sorted({s for s,_ in app(t,k)}-set(A))
        io={q:(sorted(set(n.index[n.Rank<=q])-set(b.index[b.Rank<=q])),sorted(set(b.index[b.Rank<=q])-set(n.index[n.Rank<=q]))) for q in (20,40,90)}
        fl={c:[s for s in b.index if str(b.at[s,c])!=str(n.at[s,c])] for c in ('Above 50 EMA','Near 52W High')}
        print(f"\n== {k} {t}: touched {len(A)}, older than 12 months {len(late)} {late[:12]} ({[int(mv[s]) for s in late if s in mv][:12]}); all changed {int((mv!=0).sum())}; neighbours at most {int(oth.abs().max())}; in/out {io}; flags {fl}")
        for s,ds in A.items():
            if s not in b.index: print('  not ranked',s); continue
            p=dv[(dv.symbol==s)&dv.date.isin(pd.to_datetime(ds))].groupby('date').amount.max(); c=cl[s].dropna()
            amt=[(f"Rs {p.get(pd.Timestamp(d),np.nan):g}",round(100*p.get(pd.Timestamp(d),np.nan)/c[c.index<d].iloc[-1],1),round(100*(c[c.index>=d].iloc[0]/c[c.index<d].iloc[-1]-1),1)) for d in ds]
            rows.append((k,t,s,int(b.Rank[s]),int(n.Rank[s]),int(mv[s]),ds,amt)); print(f"  {s:12s} {int(b.Rank[s]):4d} -> {int(n.Rank[s]):4d} ({int(mv[s]):+d}) {' '.join(ds)} {amt}")
# large payouts of ranked shares that the rule did not take out
al=set().union(*[set(R['f4off',k].index) for k,_ in L]); done={(s,d) for k,_ in L for s,d in app('f4p03',k)}
print('\nnot taken out though 3% or more:')
for r in dv[(dv.date>Y0)&(dv.date<=END)&dv.symbol.isin(al)].sort_values(['symbol','date']).itertuples():
    if r.symbol in cl and len(cl[r.symbol].dropna()[:r.date])>1:
        c=cl[r.symbol].dropna(); p=c[c.index<r.date].iloc[-1]; y=r.amount/p
        if y>=.03 and (r.symbol,str(r.date.date())) not in done: a=c[c.index>=r.date]; print(' ',r.symbol,r.date.date(),f'Rs {r.amount:g} {100*y:.1f}% move {100*(a.iloc[0]/p-1) if len(a) else np.nan:.1f}%')
pd.DataFrame(rows,columns=['list','rule','share','old','new','moved','dates','paid']).to_csv(C+'f4/table.csv',index=False)
