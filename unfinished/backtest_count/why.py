import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
eb=pd.read_pickle(W+'early_bars.pkl')
for nm,mo in [('JINDLSTRIP','1999-08'),('ATLASCYCLE','1999-09'),('JPIND','1999-10'),('ATCOM','1999-11'),('UNITEDBREW','1999-12'),('TVSELEC','2000-02'),('BBTC','2000-07'),('TORNTPHARM','1999-08')]:
    e=[e for e in ENDS if str(D[e])[:7]==mo][0]; j=C.index(nm); s=e-1; q=sig['out'][(e,1)]
    sc,_=scores(e,1,M[e],(.01,.99)); h=X[:s+1,j]; ix=np.where(np.isfinite(h))[0]; ix=ix[D[ix]>=D[s]-pd.DateOffset(years=1)]; g=np.diff(D[ix].values).astype('timedelta64[D]').astype(int)
    b=eb[(eb.company==nm)&(eb.date<=D[s])&(eb.date>D[s]-pd.DateOffset(years=1))]
    print(nm,D[s].date(),'px',X[s,j],'hi',q['hi'][j],'e50',E50[s,j],'score',sc[j],'sess',len(ix),'longest hole',g.max() if len(g) else None,D[ix[:-1]][g.argmax()].date() if len(g) else '','sec',sec[j],'sh',q['sh'][:,j].round(2),'exch',b.exchange.value_counts().to_dict(),'med share',round(b.market_share.median(),1))
