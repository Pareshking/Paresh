from lib import *
M=list(r.Symbol); P=L[M]
wk=P[P.index.isin([d for d in P.index if d in set(P.index[::1])])]
days=P.index[P.index>=T-pd.DateOffset(years=2)]; w=P.loc[days].iloc[::-5].iloc[::-1].pct_change(fill_method=None)*100
print('median abs weekly (2y)',w.abs().stack().median(),'this week', ((P.loc[T]/P.loc['2026-12-24']-1).abs()*100).median())
h=json.load(open(D+'membership_history.json'))['indices']['nifty_total_market']; print(h.keys())
ix=pd.read_csv(D+'nse_total_market.csv',parse_dates=['date']).set_index('date').close
p=L['HDFCBANK'].dropna(); x=p[p.index>=pd.Timestamp('2026-01-16')]; print('HDFCB max from 16 Jan 26',x.max(),x.idxmax(),p.iloc[-1]/x.max()-1, 'from 1 Jan', p[p.index>='2026-01-01'].head(12).to_dict())
# dividends from actions
a=pd.read_parquet(D+'nse_prices/actions.parquet'); a['ex_date']=pd.to_datetime(a.ex_date); d=a[(a.kind=='dividend')&(a.ex_date>T-pd.DateOffset(years=1))&(a.ex_date<=T)]; print('div rows',len(d),'750 payers',d[d.symbol.isin(M)].symbol.nunique())
am=d.purpose.str.extract(r'(?:RS?E?\.?\s*)(\d+(?:\.\d+)?)\s*(?:PER|/-|PE|P)')[0].astype(float); print('unparsed',am.isna().sum(),d[am.isna()].purpose.head(8).tolist())
d=d.assign(am=am); s=d[d.symbol.isin(M)].groupby('symbol').am.sum(); y=s/c.loc[T].reindex(s.index)*100; print('over 3%',(y>3).sum(),'ITC',s.get('ITC'),'BOSCH',d[d.symbol=='BOSCHLTD'][['ex_date','purpose']].values.tolist())
# old: shares in 2010
L0=L.loc[:'2010-01-31']; print('2010-01-04 count',L.loc['2010-01-04'].notna().sum()); n5=pd.read_csv(D+'indices/ind_nifty500list.csv').Symbol; print('500 then',L.loc['2010-01-04'].reindex(n5).notna().sum(), len(n5))
b=L[M].apply(lambda s:s.first_valid_index()); print('began after 2021',(b>'2021-12-31').sum(),'last year',(b>T-pd.DateOffset(years=1)).sum()); bs=S[M].apply(lambda s:s.first_valid_index()); print('S began',(bs>'2021-12-31').sum(),(bs>T-pd.DateOffset(years=1)).sum())
# last ten days lists counts
for l in ('nifty50','niftynext50','niftymidcap150','niftysmallcap250','niftymicrocap250_','niftytotalmarket_','nifty1000_'):
    import glob,os
    f=glob.glob(D+f'indices/ind_{l}*'); print(f and (os.path.basename(f[0]),len(pd.read_csv(f[0])),os.path.getsize(f[0])))
print(open(D+'indices_sync_meta.json').read())
