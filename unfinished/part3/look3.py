import pandas as pd, numpy as np, json, sys
A='/tmp/claude-0/s/023438141657/scratchpad/audit2/'; D=A+'site/data/'
sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/wpast')
from src.loaders.nse_identity import symbol_changes
ch=symbol_changes(); print(ch[ch.date>'2024-06-04'].to_string()[:6000])
m=json.load(open(D+'membership_history.json'))
from src.engine.index_universe import index_history
from src.engine.membership import members_on
L=pd.read_parquet(A+'files/nse_long_close.parquet')
eq=pd.read_csv(D+'reference/nse/equity_l.csv'); eq.columns=[c.strip() for c in eq.columns]
cl=pd.read_csv(D+'reference/nse_classification.csv').set_index('Symbol'); tm=pd.read_csv(D+'indices/ind_niftytotalmarket_list.csv'); print('industry = Sector?', (tm.set_index('Symbol').Industry==cl.Sector.reindex(tm.Symbol)).mean()); x=tm.set_index('Symbol').Industry; y=cl.Sector.reindex(tm.Symbol); print(pd.DataFrame({'a':x,'b':y})[x!=y].head(10))
for d in ('2024-06-04','2026-04-08'):
    for k in ('nifty_total_market','nifty_50','nifty_next_50','nifty_midcap_150','nifty_smallcap_250','nifty_microcap_250','nifty_500'):
        s=members_on(index_history(k,m),d,canonical=True); print(d,k,len(s),'no close on day',[z for z in s if z not in L.columns or pd.isna(L.at[pd.Timestamp(d),z])], 'not in equity_l', len(s-set(eq.SYMBOL)),'not in classification',len(s-set(cl.index)))
h=pd.read_csv(D+'reference/historical_industries.csv'); print(h.head(3).T)
print([c for c in L.columns if c in('TMPV','TATAMOTORS','TMCV','HEG','HEGAM','ICICIPRULI','ICICILIFE','ZOMATO','ETERNAL')], L[['TMPV']].first_valid_index())
