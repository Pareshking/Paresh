from lib import *
R=r.set_index('Symbol')
for s in ('LAURUSLABS','DIVISLAB','ITC'):
    p=S[s].dropna()
    for m in (1,3,6,9,12):
        t0=p[p.index<=T-pd.DateOffset(months=m)].index[-1]; w=p[p.index>=t0]; lr=np.log(w).diff().dropna(); v=np.log(w.iloc[-1]/w.iloc[0])/(lr.std()*np.sqrt(len(lr))); v2=np.log(w.iloc[-1]/w.iloc[0])/(w.pct_change().dropna().std()*np.sqrt(len(lr)))
        print(s,m,round(v,3),round(v2,3),round(R.loc[s,f'{m}M Sharpe'],3))
# ratnaveer
rd=pd.read_pickle('raw_dec.pkl'); print(rd[(rd.symbol=='RATNAVEER')&(rd.date>='2026-12-18')][['date','series','close','prev_close','high','low','value']]); print(c['RATNAVEER'].tail(9))
# oct fall 7-23 oct: list
b=json.load(open(D+'record_books.json')); print(b.keys(), {k:list(v.keys()) for k,v in b.items()})
