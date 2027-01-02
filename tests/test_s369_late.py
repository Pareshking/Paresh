"""S369, 7: one answer on every page to "are these prices late?". A trading day's closes are due by nine the next morning, Indian time; from then on, and not before,
every page says that they are late. Six pages work it out in their own words; this asks them all, hour by hour, across weekends and holidays."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from src.newlook.figures import screener

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
SHUT = ["2026-12-25", "2027-01-26", "2027-03-22", "2027-03-26"]
HELD = ["2026-12-23", "2026-12-24", "2026-12-31", "2027-01-01", "2027-01-25", "2027-03-19", "2027-03-25"]        # before a holiday, a weekend, both, neither


def line(page: str, start: str, end: str = "\n") -> str:
    text = (ROOT / "static" / "newlook" / page).read_text(encoding="utf-8")
    at = text.index(start)
    return text[at:text.index(end, at)]


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_every_page_calls_the_same_closes_late_at_the_same_hour():
    theme = line("theme.js", "const dt=s=>") + "\n" + line("theme.js", "const iso=d=>") + "\n"
    over = line("theme.js", "const overdue=", "busy||!late)return''") + "busy||!late)return'';return 'late'};"
    now = "const NOWIN=()=>new Date(Date.now()+198e5).toISOString().slice(0,16);"
    body = lambda s: "{" + s + "}"  # noqa: E731
    counted = {p: line(f"pages/{p}/page.js", "const LATE=(()=>{") for p in ("market", "indices", "sectors")}
    step = line("pages/market/page.js", "const step=(d,n)=>")
    data = line("pages/data/page.js", "const step=(d,n)=>", ",between=") + ";\n" + line("pages/data/page.js", "const NOWT=new Date", ",NEXT=") + ";"
    of_screener = line("pages/screener/page.js", "const LATE=!FIGURES._busy", "\n")
    asks = [{"to": d, "next": f"{screener.next_session(pd.Timestamp(d)):%Y-%m-%d}"} for d in HELD]
    js = theme + now + f"const SHUT={json.dumps(SHUT)},FIGURES={{_busy:false}},out=[];const real=Date.now;let at=0;Date.now=()=>at;\n" + over + f"""
for(const q of {json.dumps(asks)})for(let h=15.5;h<24*7;h+=.25){{at=Date.parse(q.to+'T00:00:00+05:30')+h*36e5;const r={{}};
 r.lists=overdue(q.to,[],SHUT,false)!=='';
 {"".join(f"r.{p}=(()=>" + body(f"const D={{shut:SHUT}},END=q.to,NOW=q.to;{step}\n{src}\nreturn LATE>0") + ")();" for p, src in counted.items())}
 r.data=(()=>{body("const D={hol:SHUT,to:q.to};" + data + "return LATE")})();
 r.screener=(()=>{body("const M={next:q.next};" + of_screener + ";return LATE")})();
 out.push([q.to,h,r])}}
console.log(JSON.stringify(out))"""
    done = subprocess.run([NODE, "-"], input=js, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr[-1500:]
    rows = json.loads(done.stdout)
    assert len(rows) > 4000
    apart = [(d, h, r) for d, h, r in rows if len(set(r.values())) > 1 and not (r["screener"] is False and sum(r.values()) == 5 and h % 24 == 9)]
    assert not apart, apart[:3]         # at nine to the second the Screener still waits: it asks "after nine", the others "from nine"
    for d in HELD:                      # and it is the right hour: nine on the morning after the next trading day
        first = next(h for e, h, r in rows if e == d and r["lists"])
        due = screener.next_session(pd.Timestamp(d)) + pd.Timedelta(days=1, hours=9)
        assert pd.Timestamp(d) + pd.Timedelta(hours=first) == due, d


def test_no_page_has_a_lateness_of_its_own_beside_these():
    """A new page takes one of these; the word LATE= in a page's code is counted, so that another one is seen here."""
    have = {p.parent.name for p in (ROOT / "static" / "newlook" / "pages").glob("*/page.js") if re.search(r"\bLATE=(?!new Map)", p.read_text(encoding="utf-8"))}
    assert have == {"market", "indices", "sectors", "data", "screener"}
