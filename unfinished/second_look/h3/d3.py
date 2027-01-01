from lib import *
o=pd.read_pickle('odiff.pkl'); s750=set(r.Symbol); s1=set(r1.Symbol)
o['u']=['750' if s in s750 else '1000' if s in s1 else 'nano' for s in o.s]
print(o.groupby([o.date.dt.to_period('M'),'u']).size().unstack())
u=o[~o.listed&(o.u!='nano')]; u['d']=(u.ex-u.our).abs(); print(len(u)); print(u.sort_values('d').tail(40).to_string())
print('L based')
raw=pd.read_pickle('raw24.pkl'); raw=raw[raw.series.isin(['EQ','BE','BZ'])]
X=raw.sort_values(['symbol','date','series']).drop_duplicates(['symbol','date']).pivot(index='date',columns='symbol',values='close')
# are S closes the exchange closes after un-adjusting? compare latest factor-free stretch for nano
for s in ['UEL','ELCIDIN','GRANDOAK']:
    if s in X: print(s,pd.DataFrame({'S':S[s],'X':X[s]}).dropna().tail(4))
