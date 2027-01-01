from mine import *
ref='origin/main'; L=Lists(ref); P=joined(closes(),renames(ref)).ffill(limit=5); s=T('2026-11-30'); m=[c for c in L.idx('nifty_500',s) if c in P]; X=P.loc[:s,m].iloc[-200:]; ok=X.notna().all(); b=(X.iloc[-1]>X.mean())[ok].mean()
r=pd.read_pickle(S+'lock/mine_screener.pkl')['breadth_long']; c=r['curve'].copy(); c.iloc[-1]=c.iloc[0]*(1+r['before_jan_cost']/100); d=c.pct_change().dropna(); cash=1.065**(1/252)-1; e=1 if b>.6 else .5
print('Nifty 500 above their 200-day average, 30 Nov:',round(b*100,2),'of',int(ok.sum()),'-> invested',e,'| December with it',round((np.prod(1+e*d+(1-e)*cash)-1)*100,4),'| alone',round(r['before_jan_cost'],4)); print(c.head(3),len(c))
