import pandas as pd, numpy as np; S='/tmp/claude-0/s/023438141657/scratchpad'; W=f'{S}/f2_work'
T=pd.read_pickle(f'{W}/o_table.pkl'); full=pd.read_pickle(f'{W}/n_full.pkl'); a=pd.read_parquet(f'{W}/b_actions.parquet'); a['ex_date']=pd.to_datetime(a['ex_date']); codes=pd.read_pickle(f'{W}/e_codes.pkl')
names=['ITC','ABFRL','PTC','FMGOETZE','EDELWEISS','UNIONBANK','RPOWER','DLF','WAAREERTL','SHILCTECH','WALCHANNAG','TIL','IDEA','ITDC']
import json; ren=json.load(open(f'{W}/b_report.json'))['renames_landed']; olds={s:[s]+[o for o,n in ren.items() if n==s] for s in names}
allsym=sorted({x for v in olds.values() for x in v})
p=pd.read_parquet(f'{S}/pbuild_work/in/nse_raw_pack.parquet',columns=['date','mkt','series','symbol','close','prev_close','volume'],filters=[('symbol','in',allsym)]); p['date']=pd.to_datetime(p['date'])
e=pd.read_parquet(f'{W}/dl/nse_early_raw.parquet',columns=['date','series','symbol','close','volume'],filters=[('symbol','in',allsym)]); e['date']=pd.to_datetime(e['date']); e=e[e.date<'2008']
p=pd.concat([e,p]); p=p[p.series.isin(['EQ','BE','BZ','AE','SM','ST'])]
bd=pd.read_parquet(f'{W}/e_bse.parquet'); bd['date']=pd.to_datetime(bd['date'])
for s in names:
    r=T.loc[s]; x=full[s]['x']; q=p[p.symbol.isin(olds[s])].sort_values(['date','series']).drop_duplicates('date').set_index('date'); b=bd[bd.code==codes.at[s,'code']].drop_duplicates('date').set_index('date')['close']
    pr=q['close'].get(r.new_day,np.nan); bp=b.get(r.new_day,np.nan); base=pr if r.exchange=='NSE' else bp
    print(f'\n{s}: old {r.old_high} ({str(r.old_day)[:10]}) new {r.new_high} on {str(r.new_day)[:10]} {r.exchange}; printed NSE {pr} series {q.series.get(r.new_day,"-")} vol {q.volume.get(r.new_day,0)}, BSE {bp}; Screener since 2000 {r.screener_2000_high}; certain {r.certain}; reason {r.reason}')
    P=(q['close'] if r.exchange=='NSE' else q['close'].combine_first(b)).sort_index(); P=P[P.index>=r.new_day]; k=(x/P).dropna(); st=k/k.shift(1); tot=1.0
    for d in st.index[(st-1).abs()>4e-3]:
        i=P.index.get_loc(d); f=1/st[d]; tot*=f; t=a[a.symbol.isin(olds[s])&((a.ex_date-d).abs()<=pd.Timedelta(days=6))&a.kind.ne('other')]['purpose'].unique()[:3]
        print(f'   {d:%Y-%m-%d}: close before {P.iloc[i-1]} ({P.index[i-1]:%d %b}), on the day {P.iloc[i]} -> move {P.iloc[i]/P.iloc[i-1]:.4f}; factor used {f:.4f}; list: {list(t)}')
    print(f'   {base} x {tot:.5f} = {base*tot:.2f}')
