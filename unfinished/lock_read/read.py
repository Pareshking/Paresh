"""After the lock: read.py <ref before> <ref after>. Every record's December and January beside my own count; every older month must be unchanged."""
from mine import *
a,z=sys.argv[1:3]; F={'750':'track_record','nano':'track_record_nano','combined':'track_record_combined','1000':'track_record_1000','recommendation':'track_record_shadow',**{k:f'track_record_shadow_{k}' for k in('high90','breadth_long','skip5','loose_exit','loose_exit_skip5')}}
M={k:pd.read_pickle(S+f'lock/mine_{k}.pkl') for k in('screener','nse')}; ren=renames(z); j=lambda r,p:json.loads(git(r,p))
def ov(c,b,e=.5):
    c=c.loc[:'2026-12-31'].copy(); d=c.pct_change().dropna(); cash=1.065**(1/252)-1; return (np.prod(1+e*d+(1-e)*cash)-1)*100
BK=j(z,'data/record_books.json'); BA=j(a,'data/record_books.json'); print('books on file:',{k:list(v) for k,v in BK.items()})
for k in BA:
    for m in BA[k]:
        if BK.get(k,{}).get(m)!=BA[k][m]: print('!! older book changed',k,m)
for s,f in F.items():
    try: new=j(z,f'data/{f}.json')
    except Exception as e: print(s,'NO LEDGER'); continue
    try: old=j(a,f'data/{f}.json')
    except Exception: old={'months':{}}
    ch=[m for m in old['months'] if new['months'].get(m)!=old['months'][m]]; r=new['months'].get('2026-12'); q=M['screener'][s]
    if not r: print(s,'!! NO DECEMBER'); continue
    print(f"{s:17s} locked {r['strategy']*100:8.4f} mine {q['before_jan_cost']:8.4f} diff {r['strategy']*100-q['before_jan_cost']:+.4f} | NSE prices {M['nse'][s]['before_jan_cost']:8.4f} | index {r['benchmark']*100:.4f} mine {q['index']:.4f} | {r['origin']} {r['finalized_on']} as of {r['data_as_of']} {r['config']} | older months {'CHANGED '+str(ch) if ch else 'same'} | rebuilds {len(new.get('rebuilds',[]))} v {len(old.get('rebuilds',[]))}",r.get('overlay') or '')
    key=next((x for x in ('shadow' if s=='recommendation' else s,'shadow_'+s) if x in BK),None); b=(BK.get(key) or {}).get('2026-12')
    if not b: print('    no book stored under',key); continue
    for p in sorted({x['Period Start'] for x in b['book']}):
        y=[x for x in b['book'] if x['Period Start']==p]; have={ren.get(x['Symbol'],x['Symbol']) for x in y if x['Weight %']>0}
        m={'2026-12-01':'dec','2026-12-31':'jan'}.get(p)
        if m:
            w=set(q[m]['kept'])|set(q[m]['new']); ww=q['w1'] if m=='dec' else q['w']; dw=max(abs(x['Weight %']-100*ww.get(ren.get(x['Symbol'],x['Symbol']),0)) for x in y if x['Weight %']>0)
            print('    ',p,len(have),'names','SAME' if have==w else f'only locked {have-w} only mine {w-have}',f'largest gap in weight {dw:.3f}',f"buys {sum('BUY' in x['Action'] for x in y)} sells {sum('SELL' in x['Action'] for x in y)}")
