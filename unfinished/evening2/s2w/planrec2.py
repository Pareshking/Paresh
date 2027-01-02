import sys; sys.path[:0]=["/tmp/claude-0/s/023438141657/scratchpad/n500/s2w"]; sys.argv=["x","",""]
import planrec as P, pandas as pd
sysn="750"; days=P.days; own=days[days.to_period("M")==pd.Period("2026-12")]; signal,lock=own[-2],own[0]; ex=pd.Timestamp("2026-12-15")
names=sorted(P.members_on(P.systems.membership_for(sysn),P.rebalance_calendar.member_day(signal).date(),canonical=True))
base,_=P.rank(names,signal,P.mid(names,days[-1])); order=base.sort_values("Rank")["Symbol"].tolist()
S0,C0,A0=P.store.copy(),P.full["closes"].copy(),P.full["actions"].copy()
for at in (3,12,40,75):
    s=order[at-1]; c=C0[s].dropna(); before=c[c.index<ex].iloc[-1]; D=round(.15*before,2)
    f=1-D/before
    P.store=S0.copy(); col=P.store[(s,"Close")].astype(float); P.store[(s,"Close")]=col.where(col.index<ex,col*f)
    cl=C0.copy(); cl.loc[cl.index>=ex,s]*=f; P.full["closes"]=cl
    P.full["actions"]=pd.concat([A0,pd.DataFrame([{"symbol":s,"series":"EQ","kind":"dividend","ex_date":ex,"purpose":f"DIVIDEND - RS {D} PER SHARE","price_factor":float("nan"),"face_value":10.}])],ignore_index=True)
    r=[t.set_index("Symbol")["Rank"] for t in (P.rank(names,signal,P.mid(names,lock))[0],P.rank(names,signal,P.mid(names,signal))[0])]
    print(f"{s}: payout Rs {D} (15%) on 15 Dec; without it {at}; plan on 30 Dec {int(r[0][s])}; record {int(r[1][s])}",flush=True)
