from lib import *
D0=json.load(open('fig_data.json'))['D']
for f in D0['files']: print(f)
for k,v in D0.items():
    if k not in ('files','co','ses','ch','events','history','rows'): print(k,json.dumps(v,ensure_ascii=False)[:500])
a=pd.read_parquet(D+'nse_prices/actions.parquet'); a['ex_date']=pd.to_datetime(a.ex_date); d=a[(a.kind=='dividend')&(a.ex_date>T-pd.DateOffset(years=1))&(a.ex_date<=T)].copy()
d['am']=d.purpose.map(lambda s: sum(set(float(x) for x in re.findall(r'R[SEse]\.?\s*-?\s*(\d+(?:\.\d+)?)',s))))
print('zero',(d.am==0).sum(),d[d.am==0].purpose.head(5).tolist())
e=d.groupby(['symbol','ex_date']).am.max().reset_index(); s=e[e.symbol.isin(r.Symbol)].groupby('symbol').am.sum(); y=s/c.loc[T].reindex(s.index)*100; print('over3 unadjusted for splits',(y>3).sum(), y.sort_values(ascending=False).head(8).round(1).to_dict())
