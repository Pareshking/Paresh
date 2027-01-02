"""S437 to S439 on Sectors: figures of two spans stand as figures, a reading says what it counts, and nothing stands out by a fixed rule. And the finds of 2 January 2027
on that page. Each test fails on the code of that morning."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.test_s388_second_reader import cut, said

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "sectors"
JS, HTML, CSS = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html", "css"))
plain = lambda html: re.sub(r"<[^>]*>", "", html)  # noqa: E731
SMALL = "const p0=(v,u='')=>{const r=Math.round(v);return(r>0?'+':r<0?'−':'')+Math.abs(r)+u},low=s=>s[0].toLowerCase()+s.slice(1),whose=s=>s+(/s$/.test(s)?'’':'’s');"


# ── S437: two spans, two figures ──────────────────────────────────────────────

def ask(question: str, upto: str) -> str:
    return "const ASK={\n" + cut("sectors", f" {question}:{{by:", upto) + "}};"


def test_two_spans_are_two_figures_each_under_its_span():
    """"+10.5% in six months, +2.0% in the last": 6M and 1M stand once in the head, the rows hold figures only."""
    before = "const NA='–',pcs=v=>(v<0?'−':'+')+Math.abs(v).toFixed(1)+'%',day=s=>s.slice(5),M1='2026-12-01',M3='2026-10-01',longDay=s=>s,NOW='',ALL={above:[[1,2],[0,0]]},of100=()=>1;"
    o = {"sp": {"6": [19.1, 10.49, 67], "1": [6.9, 2.0, 67]}, "up": [[50, 67], [47, 67], [45, 67]]}
    got = said(ask("strong", "\n  ax:") + "const out=[ASK.strong.lt(),ASK.strong.sy(o)];", [{"o": o}, {"o": {**o, "sp": {}}}], before + "const pt0=v=>v;")
    assert got == [[["Its middle company", "6M", "1M"], ["+10.5%", "+2.0%"]], [["Its middle company", "6M", "1M"], ["–", "–"]]]
    assert said(ask("most", "\n  ax:") + "const out=[ASK.most.lt(),ASK.most.sy(o)];", [{"o": o}], before)[0] == [["Above their average on", "12-01", "10-01"], ["47 of 67", "45 of 67"]]


def test_on_a_phone_each_figure_has_its_span_before_it():
    """No head stands over them there: "6M +10.5%" and "1M +2.0%". On a computer the span is for the ear alone."""
    piece = cut("sectors", "o.sy(z).map(", ";$('.cn',r)") + ";"
    got = said("const out=" + piece, [{"z": 0, "S1": "6M", "S2": "1M", "v": ["+10.5%", "+2.0%"]}, {"z": 0, "S1": "", "S2": "1Y", "v": ["", "+17.8%"]}], "const o={sy:()=>CASE.v};")
    assert got == ["<span><i>6M</i> +10.5%</span><span><i>1M</i> +2.0%</span>", "<span></span><span><i>1Y</i> +17.8%</span>"]
    assert "@media (min-width:48em){.sy i{position:absolute" in CSS and ".se>summary>.sy{display:none}" not in CSS


def test_the_heads_of_the_tables_hold_spans_as_figures():
    heads = re.findall(r"""<th scope="col"[^>]*>([^<$]*)</th>|\['([^'\]]*)',x=>SH""", JS)
    assert not [h for h in heads if re.search(r"\bmonths?\b", "".join(h))], heads
    assert "SPN=[['1','1M'],['3','3M'],['6','6M'],['12','1Y']]" in JS


# ── S438: a reading says what it counts ───────────────────────────────────────

SAYS = cut("sectors", "const EACH=", "\npart('c-share'") + ";"


def test_the_five_endings():
    got = said(SAYS + "const out=[0,19,20,40,41,60,61,80,81,100].map(stands);", [{"G": {"sector": {}}}])[0]
    assert got == ["among the weakest"] * 2 + ["weaker than most"] * 2 + ["about the middle"] * 2 + ["better than most"] * 2 + ["among the strongest"] * 2


def test_how_many_did_worse_is_a_sentence():
    """"Healthcare, a share at −15%. 8 of 73 companies of a year ago did worse. 11 of 100": the last figure had no words, and nothing said what it means."""
    piece = SAYS + "const mvw=()=>p0(mv,'%')||'0%'," + cut("sectors", "its=p=>", "\n put('n12'") + "const s=sum(k),out=[s.h,...s.r.map(r=>(r[1]+' '+r[2]).trim())].join(' ');"
    health, tele = [[v, str(v)] for v in [-40.0] * 8 + [5.0] * 65], [[v, str(v)] for v in [-20.0, -10.0]]
    of = {"G": {"sector": {"H": {"yr": health}, "T": {"yr": tele}}}, "SEC": {"H": "Healthcare", "T": "Household goods"}}
    got = said(piece, [dict(of, mv=-15, k="H"), dict(of, mv=-60, k="H"), dict(of, mv=60, k="T"), dict(of, mv=-15, k="T"), dict(of, mv=6, k=None), dict(of, mv=-15, k=None)], SMALL + "const SX=k=>G.sector[k];")
    assert got == ["8 of healthcare’s 73 companies did worse than −15% over the past year, 11 in every 100. A share at −15% is among its weakest.",
                   "None of healthcare’s 73 companies did worse than −60% over the past year. A share at −60% would be its weakest.",
                   "All of household goods’ 2 companies did worse than +60% over the past year. A share at +60% would be its strongest.",
                   "1 of household goods’ 2 companies did worse than −15% over the past year, 50 in every 100. A share at −15% is about the middle.",
                   "All 75 companies did worse than +6% over the past year. A share at +6% would be the strongest.",
                   "9 of all 75 companies did worse than −15% over the past year, 12 in every 100. A share at −15% is among the weakest."]


def test_one_of_hundreds_is_not_none_in_every_hundred():
    assert said(SAYS + "const out=[inEach(1,749),inEach(748,749),inEach(1,100)];", [{"G": {"sector": {}}}])[0] == ["fewer than 1 in every 100", "more than 99 in every 100", "1 in every 100"]


def test_who_is_counted_is_said_where_the_picture_is_explained():
    assert "was in the Nifty Total Market on ${full(Y1)}: those that have left it since count too, with their last price" in JS and 'data-t="counted12"' in HTML


def test_no_figure_of_a_reading_is_without_words():
    """`[B,pcs(e[r.n]),'','sq']`: a figure alone, and nobody can say of what."""
    assert not re.findall(r"\[[^\[\]]*\w\)?\]?[^\[\]']*,''(?:,'sq')?\]", re.sub(r"/\*.*?\*/", "", JS)), "a figure with empty words"
    for old in ("'middle one; most by", "of a year ago did worse", "'above that day’s price'", "`without ${cs(b[0])} (${b[1]}%)`"):
        assert old not in JS


# ── S439: nothing by a fixed rule ─────────────────────────────────────────────

def test_only_the_chosen_row_is_bold():
    """"Technology" was bold in every state: it had been the example in the drawing. Names are bold where the row is the chosen one, never by what they are called."""
    bold = re.findall(r"([^,({;]*)\?'v':'n'", JS)
    assert len(bold) >= 10 and {b.split("=>")[-1].split("b=")[-1].strip() for b in bold} <= {"i===on", "j===on", "k===own", "j===P[on][0]", "r===P[on][0]", "q.bold", "r)"}, bold      # the last: `o.strong?.(r)`
    assert not re.search(r"(?:rest|R\.find\w*)\S{0,40}'(?:State-owned banks|Information Technology)'", JS)


def test_the_chosen_row_is_framed_from_the_start_and_a_touch_chooses_another():
    piece = cut("sectors", "function picks(", "\n/* the two inks")
    js = """const log=[],scrub={value:0,on:{},addEventListener(k,f){this.on[k]=f}},f={_paint(){log.push(['paint',o.rest,o.draw(1,1).svg])}},$=()=>scrub,frame=(f,o)=>log.push(['first',o.rest,o.draw(1,1).svg]),requestAnimationFrame=g=>g();
""" + piece + """
const o={tip:i=>'row '+i,draw:(w,g,on)=>({svg:'bold'+on+'<g class="cur"></g>',cur:i=>'['+i+']',...(whole?{whole:i=>'{'+i+'}'}:{})}),...(whole?{rest:'the whole row'}:{})};picks(f,o,start);
scrub.on.pointerdown();scrub.value=2;scrub.on.pointerdown();scrub.on.pointerup();scrub.value=3;scrub.on.keyup({key:'Tab'});scrub.on.keyup({key:'ArrowRight'});const out=log;"""
    a, b = said(js, [{"start": 0, "whole": False}, {"start": 0, "whole": True}])
    assert a == [["first", "row 0", 'bold0<g class="on">[0]</g><g class="cur"></g>'], ["paint", "row 2", 'bold2<g class="on">[2]</g><g class="cur"></g>'], ["paint", "row 3", 'bold3<g class="on">[3]</g><g class="cur"></g>']]
    assert b[0][1:] == ["the whole row", 'bold0<g class="on">{0}</g><g class="cur"></g>'] and b[1][1:] == ["row 0", 'bold0<g class="on">[0]</g><g class="cur"></g>']


def test_the_bars_are_named_by_their_looks():
    for old in ("in the colour of the text", "letters\\u2019 colour", "Paler:", "paler: the second"):
        assert old not in JS + HTML
    assert "DARK+' bar: price. '+PALE+' bar: profit." in JS and "@media (prefers-color-scheme:dark){.byday{display:none}.bynight{display:inline}}" in CSS


# ── the finds ─────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("question", ["one", "fell"])
def test_the_line_under_the_questions_speaks_of_the_list_that_stands_there(question):
    """"One company can be the sector", over a list of 27 industries."""
    piece = cut("sectors", "const kindOf=", "\nconst ASK") + ";" + ask(question, "\n  fig:").rstrip("};").rstrip(",") + "}};"
    a, b = said(piece + f"const out=ASK.{question}.say();", [{"lv": "sector"}, {"lv": "industry"}], "const p1=(v,u='')=>v+u,ALL={mid:{12:-10.4}},HELD={told:2026};")
    assert "sector" in a and "industr" not in a and "industr" in b and "sector" not in b


def test_a_share_without_a_year_or_a_drawn_sector_does_not_keep_the_figures_of_the_one_before():
    """Dhoot Transmission, new on the exchange, was told with the +0.6% of JK Paper; JK Paper, of forest products, with the row of finance."""
    piece = cut("sectors", "take1=x=>{", ";\n /* a company whose code") + ";"
    js = """const out=[];let mv=0.6,own='F',mine=null,short=false;const inp={},o={},say=t=>out.push(t),again=()=>out.push([mv,own,short,o.rest]),$=()=>({setAttribute(){}}),mvw=()=>mv+'%',co=x=>x,adj=k=>k,low=s=>s,pcs=v=>v+'%',ALL={mid:{12:-10}},SEC={A:'autos',F:'finance',P:'forest products'},
G={sector:{A:{sp:{12:[0,5]}},P:{sp:{}}}},R=['A','F'],P=[],tp=()=>'dot',sum=k=>'sum of '+k,who=new Map([['NEW',{k:'A'}],['JK',{k:'P',v:2.5,i:0}]]);const """ + piece + "take1('NEW');take1('JK');"
    got = said(js, [{}])[0]
    assert got[0].startswith("Less than a year on the exchange") and "-15%" in got[0] and got[1] == [-15, "A", True, "sum of A"]
    assert "is not drawn" in got[2] and got[3] == [2.5, None, False, "sum of null"]
