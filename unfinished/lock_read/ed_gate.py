import json,re
S='/tmp/claude-0/s/023438141657/scratchpad/lock/out/'
p='src/engine/parity_audit.py'; t=open(p,encoding='utf-8').read()
a='def _is_accepted(entry: Any, stored'
new='''def load_accepted_book(system: str, book: str, path: Path | None = None) -> dict[str, Any] | None:
    """The book of a month ("2026-12") the owner accepted although it moved since the freeze before formed it; None
    without one. Under "systems" -> <system> -> "books" -> <month>: "book" {symbol: weight as a fraction}, "reason" and
    "decided". An entry with no reason, or not yet decided, is not an acceptance. One record's entry never passes another's."""
    try:
        data = json.loads(Path(path or ACCEPTED_DRIFT_PATH).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    entry = data.get("systems", {}).get(system, {}).get("books", {}).get(book)
    return entry if entry and entry.get("book") and entry.get("reason") and entry.get("decided") else None


'''
assert t.count(a)==1; open(p,'w',encoding='utf-8').write(t.replace(a,new+a))
p='scripts/update_track_record.py'; t=open(p,encoding='utf-8').read()
a='from src.engine.parity_audit import compare_monthly_ledger, load_accepted_drift  # noqa: E402\n'; assert t.count(a)==1
t=t.replace(a,'from src.engine.parity_audit import compare_monthly_ledger, load_accepted_book, load_accepted_drift  # noqa: E402\n')
a='''            if key not in today or key not in got["books"] or moves:
                return ('''; assert t.count(a)==1
t=t.replace(a,'''            accepted = load_accepted_book(system, key) if moves and key in today and key in got["books"] else None
            if accepted and not freeze_bundle.book_moves(today[key], accepted["book"],
                                                         tol=freeze_bundle.GATE_WEIGHT_TOL, aliases=aliases):
                print(f"→ {month}: the {key} book moved since {before}'s freeze formed it ({', '.join(moves[:10])}); it is "
                      f"the book accepted ({accepted['decided']}): {accepted['reason']}")
                continue
'''+a)
a='''    bundles: there an unread'''
d='''    real bundles: there an unread bundle is said, not refused (a bundle read that does not replay still stops it).
    """
    tradebook = result.get("tradebook")'''; assert t.count(d)==1
t=t.replace(d,'''    real bundles: there an unread bundle is said, not refused (a bundle read that does not replay still stops it).

    A moved book passes only when it is, name by name and within the same tolerance, the one book the owner accepted
    for this record and month (`load_accepted_book`), and the log says so; any other move is refused as before.
    """
    tradebook = result.get("tradebook")''')
open(p,'w',encoding='utf-8').write(t)
p='src/engine/parity_accepted_drift.json'; raw=open(p,encoding='utf-8').read(); j=json.loads(raw)
why=("SHUKRAPHAR became SHUKRAMED on 1 Dec 2026. November's freeze had no close of 1 Dec under the old name and weighed it at its "
     "30 Nov close (99.98); NSE's file of 1 Dec gives 104.97 (sec_bhavdata_full_01122026). No name moved; with the real close every other "
     "weight is smaller by one factor ({f}). Put 99.98 back and the weights of November's freeze come out again")
for s,f in (('nano','0.99687'),('combined','0.99707')):
    b=json.load(open(S+f'real_{s}.json'))['books']['2026-12']
    j['systems'][s]['books']={'2026-12':{'book':dict(sorted(b.items())),'reason':why.format(f=f),'decided':''}}
out=json.dumps(j,indent=2,ensure_ascii=('\\u' in raw)); open(p,'w',encoding='utf-8').write(out+('\n' if raw.endswith('\n') else ''))
