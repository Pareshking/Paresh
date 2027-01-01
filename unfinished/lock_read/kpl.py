from mine import *
ref='origin/main'; ren=renames(ref); A=joined(closes('screener'),ren); N_=joined(closes('nse'),ren); raw=closes('screener')
for c in ('KPL','TIMEX'):
    a,b=A[c],N_[c] if c in N_ else None; print(c,'screener',a.first_valid_index(),a.notna().sum(),'nse',None if b is None else (b.first_valid_index(),b.notna().sum()))
    if b is not None: print('  days only Screener',[str(x)[:10] for x in a.index[a.notna()&b.reindex(a.index).isna()]][:12],'... only NSE',[str(x)[:10] for x in b.index[b.notna()&a.reindex(b.index).isna()]][:12]); print((a/b-1).abs().max())
cnt=((A[[c for c in A if c in N_]].notna()).sum()-(N_[[c for c in A if c in N_]].notna()).sum()).loc[lambda x:x!=0].sort_values(); print(len(cnt),cnt.head(15).to_dict(),cnt.tail(15).to_dict()); print([k for k,v in ren.items() if v=='KPL'])
