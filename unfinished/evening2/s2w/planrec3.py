"""The mend: the list's ranks with last night's report beside the closes of the lock, against the record's ranks."""
import sys; sys.path[:0]=["/tmp/claude-0/s/023438141657/scratchpad/n500/s2w"]; A=sys.argv; 
import planrec as P, pandas as pd, json, logging, pathlib
from src.loaders import nse_long, nse_prices as npx
logging.disable(logging.CRITICAL)
where=pathlib.Path("/tmp/claude-0/s/023438141657/scratchpad/n500/s2w/late.json")
def night(signal,names):
    c=P.full["closes"].loc[:signal]
    close,rep=npx.adjusted_close(c,P.full["actions"],names,notes=P.full["notes"]); rep["late_closes"]=nse_long.late_closes(close,rep)
    where.write_text(json.dumps(rep,default=str)); return rep
for sysn in A[2].split(","):
    for m in A[1].split(","):
        own=P.days[P.days.to_period("M")==pd.Period(m)]; signal,lock=own[-2],own[0]
        names=sorted(P.members_on(P.systems.membership_for(sysn),P.rebalance_calendar.member_day(signal).date(),canonical=True) or ())
        if not names: print(sysn,m,"no list"); continue
        rep=night(signal,names); R={}
        for k,cut,path in (("before",lock,None),("mended",lock,where),("record",signal,where)):
            nse_long.report_path=lambda *a,_p=path,**kw:_p
            R[k]=P.rank(names,signal,P.mid(names,cut))[0].set_index("Symbol")["Rank"]
        f=pd.DataFrame(R); b=f[f.before.ne(f.record)]; n=f[f.mended.ne(f.record)]
        print(f"{sysn} {signal:%d %b}: {len(f)} shares; report's late shares {len(rep['late_closes'])}, {where.stat().st_size//1000} KB; list not as record: before {len(b)}, mended {len(n)}")
        print("   largest before:",", ".join(f"{s} {int(r.before)}/{int(r.record)} now {int(r.mended)}" for s,r in b.assign(d=(b.before-b.record).abs()).nlargest(3,"d").iterrows()),flush=True)
