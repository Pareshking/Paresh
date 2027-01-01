import sys; sys.argv=['']
def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/lib/stock_words.py',[
 ('''    came = bool(ever) and not doubt and f.whole_life and month(ever) != month(p["from"]) and pd.Timestamp(ever) < pd.Timestamp(p["from"])      # it was traded elsewhere before the day the line begins (EFC from 2008, on the NSE since August 2025)
''','''    came = came_over(f.whole_life, p)
'''),
 ('''def _price(w: dict, f: SimpleNamespace, n: str) -> None:''','''def came_over(whole_life: bool, p: dict) -> bool:
    """Whether a share whose line begins on its first day on the NSE was traded on another exchange before (EFC: since 2008, here since August 2025)."""
    ever = p.get("ever") or ""
    return bool(whole_life and ever[:1].isdigit() and ever[:7] < p["from"][:7])


def _few(f: SimpleNamespace) -> bool:
    """Whether all we have of a share with years behind it is a handful of closes."""
    p = f.price
    return p is not None and not f.whole_life and p["sessions"] < FEW and (p.get("ever") or "")[:7] == p["from"][:7]


def _price(w: dict, f: SimpleNamespace, n: str) -> None:'''),
 ('''"fresh": f.new, "stuck": False,''','''"fresh": f.new, "few": _few(f), "stuck": False,'''),
 ('''        k, at = p["sessions"], f.traded_since
''','''        k, at = p["sessions"], getattr(f, "traded_since", None)
'''),
 ('''NOT_YET = "Not here yet"
''','''NOT_YET = "Not here yet"
FEW = 60                # fewer closes of a share that is older than they are say nothing of it: no change, no highest close
'''),
])
edit('src/newlook/figures/stock.py',[
 ('''def notes_of(g: Ground, s: str, w: dict, p: pd.Series, whole: bool, first: pd.Timestamp | None = None) -> list[list]:
    """[day, the day in words, what happened]: the listing, splits, free shares, parts split off, a new code."""
''','''def notes_of(g: Ground, s: str, w: dict, p: pd.Series, whole: bool, first: pd.Timestamp | None = None, came: bool = False) -> list[list]:
    """[day, the day in words, what happened]: the listing, splits, free shares, parts split off, a new code. `came`: it was traded on another exchange before."""
'''),
 ('''        began = [iso(p.index[0]), f"Listed, first close {cost}"]
''','''        began = [iso(p.index[0]), f"{'It came to the NSE' if came else 'Listed'}, first close {cost}"]
'''),
 ('''f"Listed. The first close we have''','''f"{'It came to the NSE' if came else 'Listed'}. The first close we have'''),
 ('''pd.Timestamp(first) if whole else None) if len(p) else [], young=young,''','''pd.Timestamp(first) if whole else None, stock_words.came_over(whole, pr)) if len(p) else [], young=young, traded_since=first if first is not None and pd.notna(first) and len(p) and first < p.index[0] else None,'''),
])
edit('static/newlook/pages/stock/page.js',[
 ("const t1=px2(P[ih].c)+', highest close'","const t1=px2(P[ih].c)+(w0.few?', highest of these':', highest close')"),
])
