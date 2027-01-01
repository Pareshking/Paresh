import sys; S='/tmp/claude-0/s/023438141657/scratchpad'; C=f'{S}/p6a'; sys.path.insert(0,C); W=f'{S}/f2_work'
import pandas as pd, numpy as np, json
from src.engine import highest_close as hc
from src.loaders.nse_prices import landed_in
full=pd.read_pickle(f'{W}/n_full.pkl'); L=pd.read_csv(f'{W}/n_log.csv',parse_dates=['day']); raw=pd.read_parquet(f'{W}/b_raw.parquet').astype(float); raw.index=pd.DatetimeIndex(raw.index).astype('datetime64[ns]')
A=pd.read_pickle(f'{W}/f_scr.pkl'); codes=pd.read_pickle(f'{W}/e_codes.pkl'); fb=pd.read_pickle(f'{W}/f_bse.pkl'); src=json.load(open(f'{W}/d_src.json')); own=pd.read_pickle(f'{W}/a_own.pkl')
st=pd.read_parquet(f'{S}/rel/screener_prices.parquet').xs('Close',axis=1,level=1).apply(pd.to_numeric,errors='coerce'); st.index=pd.DatetimeIndex(st.index).astype('datetime64[ns]')
ren=json.load(open(f'{W}/b_report.json'))['renames_landed']; v=pd.read_parquet(f'{W}/b_verdicts.parquet'); v=v[v.verdict.isin(['applied','date swapped','demerger','small, applied','rights','large dividend'])].copy(); v['to']=[landed_in(ren,s) for s in v['symbol']]
missed=pd.read_csv(f'{C}/nse_index_rebuild/live_price_corrections.csv',parse_dates=['ex_date']); notes=json.load(open(f'{C}/data/nse_prices/notes.json'))['corrections']; refused={x.split('->')[1].split(':')[0]:x for x in json.load(open(f'{W}/b_report.json'))['renames_not_joined']}
R=[('750','rankings'),('smaller','rankings_nano'),('Nifty 1000 only','rankings_1000')]; STORE=pd.Timestamp('2016-09-30'); EDGE=pd.Timestamp('2008-01-15'); rows={}
for g,f in R:
    for s,ath,ad,cmp_ in pd.read_parquet(f'{S}/rel/{f}.parquet')[['Symbol','ATH','ATH Date','CMP']].itertuples(index=False):
        if s in rows: continue
        q=full[s]; x=q['x']; hi,day=float(x.max()),x.idxmax(); isb=bool(q['bse'][day]); n=x[~q['bse']]; nf=n.index[0]; p=raw[s].dropna()
        od=pd.Timestamp(ad) if isinstance(ad,str) and ad else (st[s].idxmax() if s in st else pd.NaT)
        inf=L[(L.s==s)&L.why.str.contains('no action on file')]; un=x.copy()
        for r in inf.itertuples(): un=un.where(un.index>=r.day,un/r.f)
        alone=float(un.max())                                    # had those falls been real ones
        listed=codes.at[s,'listed'] if s in codes.index else pd.NaT; bf=fb.at[s,'bse_first'] if s in fb.index else pd.NaT; first=x.index[0]
        if first<=hc.BEGIN: whole=True
        elif bool(q['bse'].iloc[0]): whole=first>EDGE             # began on BSE inside its table
        else: whole=hc.begins(first,listed,bf)
        scr=float(A[s].max()) if len(A[s]) else np.nan
        sure=any(hc.certain(n,p,hi,day,o) for o in (float(ath),scr)) if not isb else any(o==o and abs(o/hi-1)<.01 for o in (float(ath),scr)) or not (L[(L.s==s)&(L.day>day)].size) and not len(v[(v.to==s)&(v.session>day)&~v.verdict.isin(['applied','date swapped','small, applied'])])
        dep=bool(len(inf)) and abs(alone/hi-1)>.001
        # why
        diff=(hi/ath-1)*100; at=x.asof(od) if od==od else np.nan; lev=at/ath-1 if at==at else np.nan; why=''; ev=[]
        for e in v[(v.to==s)&(v.session>od)&(v.verdict.isin(['demerger','rights','large dividend']))].itertuples() if od==od else ():
            ev.append((e.session,{'demerger':'demerger','rights':'rights issue','large dividend':'large dividend'}[e.verdict],e.move if e.verdict=='demerger' else e.bc_factor))
        for m in missed[(missed.company==s)&(missed.ex_date>od)].itertuples() if od==od else (): ev.append((m.ex_date,f'{m.action} no list holds',m.factor))
        for m in notes:
            if m['symbol']==s and od==od and pd.Timestamp(m['before'])>od: ev.append((pd.Timestamp(m['before']),'correction on file',float(m['factor'])))
        evt='; '.join(f'{k} {d:%Y-%m-%d} x{c:.4f}' for d,k,c in sorted(ev,key=lambda z:z[0]))
        if abs(diff)<=.1: why='same'
        elif day<STORE and hi>ath*1.001:
            why='before NSE: BSE close' if isb else ('high before 2010 missing' if day<pd.Timestamp('2010-01-01') else 'high of 2010 to 2016 missing')
        elif lev==lev and abs(lev)>.006 and ev: 
            k=min(ev,key=lambda z:z[2]); why={'demerger':'demerger','rights issue':'rights issue','large dividend':'large dividend'}.get(k[1],k[1])
        elif isb and day<nf: why='before NSE: BSE close'
        elif isb: why='NSE gap: BSE close'
        elif hi>ath: why='one close a week held before'
        else: why='held the other exchange\'s close'
        rows[s]=dict(list=g,old_high=round(float(ath),2),old_day=od,old_day_named=bool(isinstance(ad,str) and ad),new_high=round(hi,2),new_day=day,exchange='BSE' if isb else 'NSE',diff_pct=round(diff,2),below_old=round(min(0,(cmp_/ath-1)*100),2),below_new=round(min(0,(cmp_/max(hi,cmp_)-1)*100),2),reason=why,actions_after_old_day=evt,level_at_old_day=round(lev*100,2) if lev==lev else np.nan,
            whole=whole,sure=bool(sure),rests_on_inferred_split=dep,certain=bool(whole and sure and not dep),first_close=first,nse_first=nf,listed=listed,bse_first=bf,screener_2000_high=round(scr,2) if scr==scr else np.nan,screener_day=A[s].idxmax() if len(A[s]) else pd.NaT,
            new_pages_high=own.at[s,'high'] if s in own.index else np.nan,new_pages_day=own.at[s,'day'] if s in own.index else pd.NaT,new_pages_certain=(bool(own.at[s,'whole'] and own.at[s,'sure']) if s in own.index else None),close=cmp_,ticker_refused=refused.get(s,''),printed=p.get(day,np.nan) if not isb else np.nan)
T=pd.DataFrame.from_dict(rows,orient='index'); T.index.name='symbol'; T.to_pickle(f'{W}/o_table.pkl')
for lim in (.1,1,5): c=T.diff_pct.abs()>lim; print(lim,T[c].groupby('list').size().to_dict(),'of',T.groupby('list').size().to_dict(),'higher',int((T.diff_pct>lim).sum()),'lower',int((T.diff_pct<-lim).sum()))
c=T.diff_pct.abs()>1; print(pd.crosstab(T[c].reason,T[c]['list'])); print(pd.crosstab(T[c].certain,T[c]['list'])); print('all certain',pd.crosstab(T.certain,T['list']))
