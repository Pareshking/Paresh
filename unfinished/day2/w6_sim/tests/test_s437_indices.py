"""S437 to S442 on Indices: figures of two spans stand as figures, a reading says what it counts, nothing stands out by a fixed rule, and a word that sends the reader
elsewhere is a link. And the finds of 2 January 2027 on that page. Each test fails on the code of that morning."""
from __future__ import annotations

from pathlib import Path

from tests.test_s388_second_reader import cut, said

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "indices"
JS, HTML, CSS = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html", "css"))
COLOURS = "const INK='ink',MK='mk',MP='mp',ML='ml',I2='ink2';"
SMALL = "const p0=(v,u='')=>{if(v==null)return NA;const r=Math.round(v);return(r>0?'+':r<0?'−':'')+Math.abs(r)+u},p1=(v,u='')=>v==null?NA:(Math.abs(v)<.05?'':v>0?'+':'−')+Math.abs(v).toFixed(1)+u;"
TELL = "const tell=t=>[t.h,...t.r.map(r=>(r[1]+' '+r[2]).trim())].join(' | ');"


# ── Quarter by quarter: the words belong to the picture that is shown (I1, I2) ─

def quarters(cases: list[dict]) -> list:
    """What the picture of the quarters says for each choice: [the sentence on oil and metals is hidden, label, how to read it, reading of the last quarter, of the first]"""
    before = COLOURS + SMALL + """let got=null;const box={hidden:null},$=s=>s==='#quarters .why'?box:s,frame=(f,o)=>got=o,phone={matches:true},qn=d=>d,NA='–',
    QE=['2026-06-30','2026-09-30'],E={'Total Market':{all:[[30,20,10,9,740,750],[31,22.9,22,20,743,750]],ex:[[30,20,10,9,620,632],[38,21,26,21,626,632]]},
    'Nifty 1000':{all:[null,[32,23,22,21,989,1000]],ex:[null,[39,23,26,22,856,866]]}};""" + cut("indices", "const theN=", ",went=") + ";" + TELL
    return said(cut("indices", "function drawQ()", "\nlate('c-quart'") + "\ndrawQ();const out=[box.hidden,got.label,got.how,tell(got.tip(1)),tell(got.tip(0))];", cases, before)


def test_the_sentence_on_oil_and_metals_stands_under_its_own_picture_only():
    """On a phone "The sum runs ahead because of oil and metals" stayed under all 32 pictures: also the Nifty 50's, the sales, and without finance."""
    got = quarters([dict(q3=q, what=w, who=h) for q in ("Total Market", "Nifty 1000") for w in (0, 2) for h in ("all", "ex")])
    assert [g[0] for g in got] == [False] + [True] * 7
    assert "a whole year’s profit of the Nifty Total Market" in JS


def test_without_finance_is_said_and_who_is_counted():
    a, b, c = quarters([dict(q3="Total Market", what=0, who="all"), dict(q3="Total Market", what=2, who="ex"), dict(q3="Nifty 1000", what=0, who="all")])
    assert a[3] == "2026-09-30 on a year before | +23% profit of the middle company | +31% profit of all added together | 743 of 750 companies counted"
    assert b[3] == "2026-09-30 on a year before | +21% sales of the middle company | +26% sales of all added together | 626 of 632 companies outside finance counted"
    assert "financial" not in a[1] and "without its financial companies" in b[1] and "left out of both" in b[2] and "left out" not in a[2]
    assert "stay empty" not in a[2] and "We know which companies were in the Nifty 1000 for the last quarter only" in c[2] and c[4].endswith("we do not know which companies were in it then")
    assert "'Changed'" not in JS
