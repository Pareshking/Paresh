import pandas as pd
D='/tmp/claude-0/s/023438141657/scratchpad/x_s350/data/'
c=pd.read_csv(D+'reference/screener_companies.csv',low_memory=False); print(c.part.value_counts())
o=c[c.founders.notna()]; print(len(o),o.symbol.nunique()); print(o.groupby('period_end').symbol.nunique().tail(60).to_string()); print(o[['symbol','part','period_end','basis','founders','foreign','funds','holders','read']].head(12).to_string())
t=pd.read_csv(D+'results_told.csv'); print(t.shape,t.symbol.nunique()); print(t.groupby('quarter').symbol.nunique().to_string()); 
S='/tmp/claude-0/s/023438141657/scratchpad/s360/'
r=pd.read_csv(S+'out/results_used.csv',nrows=5); print(r.to_string())
import subprocess; print(open(S+'out/files.txt').read())
q=pd.read_csv(D+'reference/screener_quarters.csv'); print(q.groupby('quarter_end').symbol.nunique().to_string())
