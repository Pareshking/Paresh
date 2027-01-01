from lib import *
ix=pd.read_csv(D+'nse_total_market.csv',parse_dates=['date']).set_index('date').close; b=pd.read_csv(D+'benchmarks.csv',parse_dates=['date']).set_index('date'); n5=b.nifty500.dropna()
at=lambda s,d:s[s.index<=d].iloc[-1]
print('NTM since 30 Sep 2026',(ix.iloc[-1]/at(ix,'2026-09-30')-1)*100,'2025',(at(ix,'2025-12-31')/at(ix,'2024-12-31')-1)*100)
print('2022-2026 ntm',(at(ix,'2026-12-31')/at(ix,'2021-12-31')-1)*100,'n500',(at(n5,'2026-12-31')/at(n5,'2021-12-31')-1)*100)
dd=ix/ix.cummax()-1; print('ntm worst fall',dd.min(),dd.idxmin(),'first',ix.index[0])
print('n500 worst since 1999',(n5/n5.cummax()-1).min())
mc=pd.read_csv(D+'nse_market_caps.csv').set_index('Symbol').MarketCap/1e7
for f in ('nifty50','niftynext50','niftymidcap150','niftysmallcap250','niftymicrocap250'):
    l=pd.read_csv(D+f'indices/ind_{f}{"_" if "micro" in f else ""}list.csv') ; s=[x for x in l.Symbol if x in mc.index]; print(f,len(l),len(s),mc[s].median())
print('small',mc.reindex([x for x in rn.Symbol]).median())
# nifty50 not among 50 largest
n50=set(pd.read_csv(D+'indices/ind_nifty50list.csv').Symbol); print('n50 not in top50', len(n50-set(mc.sort_values(ascending=False).head(50).index)), len(n50-set(pd.Series(mc.reindex(r.Symbol)).sort_values(ascending=False).head(50).index)))
for s in ('TMPV','TMCV','IDEA','ITC','ETERNAL','LAURUSLABS','SHYAMMETL'):
    p=L[s].dropna(); pr=c[s].dropna(); w=p[p.index>=T-pd.DateOffset(years=1)]
    print(s,pr.iloc[-1],'high',w.max(),round((p.iloc[-1]/w.max()-1)*100,2),'e50',round(p.ewm(span=50,adjust=False).mean().iloc[-1],2),'e200',round(p.ewm(span=200,adjust=False).mean().iloc[-1],2),'sma50',round(p.iloc[-50:].mean(),2), 'mc',mc.get(s))
print(r.set_index('Symbol').loc[['LAURUSLABS','QPOWER','AUROPHARMA','HDFCBANK']][['Rank','Score','1M Return','6M Return','12M Return','% High','% 50 EMA']])
t1=list(json.load(open('fig_screener.json'))['DATA']['lists']['tm']); 
q=pd.read_pickle('scr.pkl'); tm=[x[0] for x in t1]; top=tm[:100]; print('smallmicro in top100',q.loc[top]['size'].isin(['Smallcap 250','Microcap 250']).sum())
print('usual traded middle of held',q.loc[[x[0] for x in t1 if x[4]]].traded.median(), [len([x for x in json.load(open('fig_screener.json'))['DATA']['lists'][l] if x[4]]) for l in('tm','n1000','small')])
J=json.load(open('fig_screener.json'))['DATA']['lists']
H={l:{x[0] for x in J[l] if x[4]} for l in J}; print({l:float(q.loc[list(H[l])].traded.median()) for l in H}, 'share',len(H['tm']&H['n1000']))
print('positive since bought: lists row sample',J['tm'][0],J['tm'][6])
