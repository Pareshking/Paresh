import json,pandas as pd,glob,re,numpy as np
A='/tmp/claude-0/s/023438141657/scratchpad/audit2'
Q=pd.read_csv(A+'/site/data/reference/screener_quarters.csv'); N=pd.read_csv(A+'/site/data/reference/nse_result_parts.csv',low_memory=False)
RF=pd.read_parquet(A+'/site/data/reference/nse/results_filed.parquet')
for f in sorted(glob.glob(A+'/h4/t/*.json')+glob.glob(A+'/h4/t2/*.json')):
    j=json.load(open(f)); t=j.get('co')
    if not j.get('DATA') or not j['DATA'].get(t): continue
    D=j['DATA'][t];W=j['W'][t]; q=D.get('q') or []
    if not q: continue
    last=(D['px'] or [[0,None]])[-1][1]
    qs=Q[Q.symbol==t].set_index('quarter_end'); ns=N[N.symbol==t].set_index('quarter_end'); rf=RF[RF.symbol==t].set_index('quarter').filed
    msg=[]
    for x in q:
        e=x['e']
        if e in qs.index:
            r=qs.loc[e]; r=r.iloc[-1] if isinstance(r,pd.DataFrame) else r
            for a,b,tol in (('sales','sales',1),('eps','eps',.011),('net','net_profit',1.1),('pbt','pbt',1.1)):
                v,w=x.get(a),r[b]
                if v is None or pd.isna(w): 
                    continue
                if abs(v-w)>tol+abs(w)*.006:
                    if a=='eps' and w and abs(v/w) in (0.5,): continue
                    msg.append(f'{e[:7]} {a} page {v} file {w}')
        if x.get('a') and pd.Timestamp(e) in rf.index:
            g=rf.loc[pd.Timestamp(e)]; g=g.min() if isinstance(g,pd.Series) else g
            if str(g)[:10]!=x['a']: msg.append(f'{e[:7]} told {x["a"]} filed {g}')
    l4=[x.get('ex') for x in q[-4:]]; e4=[x.get('eps') for x in q[-4:]]
    pe=last/sum(l4) if last and len(l4)==4 and None not in l4 and sum(l4)>0 else None
    pf=last/sum(e4) if last and len(e4)==4 and None not in e4 and sum(e4)>0 else None
    pg=j['PAID'].get(t) or {}
    small=re.search(r'costs ([\d.,]+) times',W.get('small') or '')
    print('##',t,'page n3',W.get('n3'),W.get('k3'),'| my excl',pe and round(pe,1),'filed',pf and round(pf,1),'page filed',small and small.group(1),'PAID',{k:pg.get(k) for k in ('e','t','g')},'mid',D.get('mid'),'row',D.get('row'))
    for m in msg[:12]: print('   ',m)
    if len(msg)>12: print('    ...',len(msg))
