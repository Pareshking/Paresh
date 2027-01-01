import json,pandas as pd,glob,re,numpy as np
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
C=pd.read_csv(A+'/site/data/reference/screener_companies.csv',low_memory=False); print(C.part.unique())
cal=pd.read_csv(A+'/site/data/results_calendar.csv'); pk=pd.read_parquet(A+'/files/nse_actions_pack.parquet'); pk['ex']=pd.to_datetime(pk.ex_date); pk['day']=pd.to_datetime(pk.date)
T=lambda s: re.sub('<[^>]+>','',s or '')
for f in sorted(glob.glob(A+'/h4/t/*.json')+glob.glob(A+'/h4/t2/*.json')):
    j=json.load(open(f)); t=j.get('co')
    if not j.get('DATA') or not j['DATA'].get(t): continue
    D=j['DATA'][t];W=j['W'][t]
    print('##',t,'|',T(W.get('k5')),'|',T(W.get('l5')),'|',T(W.get('h11')),'|',T(W.get('s11')))
    o=C[(C.symbol==t)&(C.part=='owners')].sort_values('period_end')
    if len(o): 
        a=o.iloc[-1]; b=o[o.period_end<=str(pd.Timestamp(a.period_end)-pd.DateOffset(days=350))[:10]]; b=b.iloc[-1] if len(b) else None
        print('   file',a.period_end,a.founders,a.foreign,a.funds,a.government,a.holders,'| year ago',None if b is None else (b.period_end,b.founders,b.foreign,b.funds,b.government), '| page last',(D.get('own') or [None])[-1])
    c=C[(C.symbol==t)&(C.part=='accounts')&(C.months==12)].sort_values('period_end').tail(3)
    if len(c) : print('   cash file',[(x.period_end[:7],x.cash_operating,None if pd.isna(x.cash_free) or pd.isna(x.cash_operating) else x.cash_operating-x.cash_free,x.cash_financing) for x in c.itertuples()],'| page',(D.get('cash') or [])[-3:],'|',T(W.get('h9')),'|',T(W.get('s9')))
    x=pk[(pk.symbol==t)&pk.purpose.str.contains('DIV',na=False)&(pk.day>='2025-12-20')].drop_duplicates('purpose')
    print('   DIV page:',T(W.get('divi')),'| file:',[(str(r.day.date()),str(r.ex.date()),r.purpose) for r in x.itertuples()])
    k=cal[(cal.symbol==t)&(cal.date>='2026-12-28')]
    print('   NEXT page:',W.get('when'),'| file:',k[['date','purpose','results']].values.tolist()[:3])
