from mine import *
ref='origin/main'; ren=renames(ref); 
P={k:joined(closes(k),ren) for k in('screener','nse')}; x=[c for c in P['screener'] if c not in P['nse']]; P['nse']=P['nse'].join(P['screener'][x]); B=json.loads(git(ref,'data/record_books.json'))
LED={'750':'track_record','nano':'track_record_nano','combined':'track_record_combined','1000':'track_record_1000','recommendation':'track_record_shadow'}
bm=pd.read_csv(io.BytesIO(git(ref,'data/benchmarks.csv')),parse_dates=['date']).set_index('date').nifty500
for sys_ in LED:
    row=json.loads(git(ref,f'data/{LED[sys_]}.json'))['months']['2026-11']; b=B['shadow' if sys_=='recommendation' else sys_]['2026-11']['book']; out=[]
    for k in P:
        A=Account(P[k]); per=sorted({r['Period Start'] for r in b}); prev=None
        for a,nx in zip(per,per[1:]+['2026-12-01']):
            N=[ren.get(r['Symbol'],r['Symbol']) for r in b if r['Period Start']==a and r['Weight %']>0]; w=1/(30 if sys_=='recommendation' else 20)
            if prev is None: A.v[T(a)-pd.Timedelta(seconds=1)]=1.
            else: A.mark(prev,a)
            A.equal(T(a),N,w); A.mark(a,nx); prev=a
        v=pd.Series(A.v).sort_index(); e=v.loc[:'2026-11-30'].iloc[-1]; o=v.loc[:'2026-10-31']; o=o.iloc[-1] if len(o) else v.iloc[0]; out.append((e/o-1)*100)
    b0=bm.loc[:'2026-10-31'].iloc[-1] if len(per)>1 else bm.loc['2026-11-02']
    print(f"{sys_:15s} record {row['strategy']*100:8.4f}  mine, same prices {out[0]:8.4f}  mine, NSE's prices {out[1]:8.4f} | index {row['benchmark']*100:.4f} mine {(bm.loc['2026-11-30']/b0-1)*100:.4f}")
