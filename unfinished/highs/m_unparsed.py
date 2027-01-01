import pandas as pd, re
S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
a=pd.read_parquet(f'{W}/b_actions.parquet'); t=a['purpose'].fillna('').str.upper()
x=a[t.str.contains(r'SPL|BON|CONSOL|SUB.?DIV|FV|REDUC|CAPITAL')&~a['kind'].isin(['split','bonus','consolidation'])&~t.str.contains('SPL(?:ECIAL)?\\.? ?DIV|SPECIAL|BONDS?\\b')][['symbol','ex_date','purpose','kind','price_factor','source']]
print(len(x)); print(x.sort_values('ex_date').to_string())
r=pd.read_parquet(f'{W}/b_verdicts.parquet'); q=r[(r.kind=='rights')&(r.bc_factor<.3)]; print(q.to_string())
q=r[(r.verdict.isin(['no move']))&(r.bc_factor<.67)]; print(len(q)); print(q.to_string())
