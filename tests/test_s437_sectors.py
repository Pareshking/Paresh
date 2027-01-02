"""S437 to S442 on Sectors: figures of two spans stand as figures, a reading says what it counts, and nothing stands out by a fixed rule. And the finds of 2 January 2027
on that page. Each test fails on the code of that morning."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.newlook.lib import sector_counts as sc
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
    assert got == ["8 of healthcare’s 73 companies of a year ago did worse than −15% over the past year, 11 in every 100. A share at −15% is among its weakest.",
                   "None of healthcare’s 73 companies of a year ago did worse than −60% over the past year. A share at −60% would be its weakest.",
                   "All of household goods’ 2 companies of a year ago did worse than +60% over the past year. A share at +60% would be its strongest.",
                   "1 of household goods’ 2 companies of a year ago did worse than −15% over the past year, 50 in every 100. A share at −15% is about the middle.",
                   "All 75 companies of a year ago did worse than +6% over the past year. A share at +6% would be the strongest.",
                   "9 of all 75 companies of a year ago did worse than −15% over the past year, 12 in every 100. A share at −15% is among the weakest."]


def test_one_of_hundreds_is_not_none_in_every_hundred():
    assert said(SAYS + "const out=[inEach(1,749),inEach(748,749),inEach(1,100)];", [{"G": {"sector": {}}}])[0] == ["fewer than 1 in every 100", "more than 99 in every 100", "1 in every 100"]


def test_who_is_counted_is_said_where_the_picture_is_explained():
    assert "was in the Nifty Total Market on ${full(Y1)}: those that have left it since count too; those that came later do not" in JS and 'data-t="counted12"' in HTML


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


def test_back_from_a_share_brings_the_list_its_question_and_the_open_row_back():
    """Industries by Largest, Banks open, a share pressed in it, Back: the list was sectors by strength again, every row shut, the height kept: one stood at Construction."""
    piece = cut("sectors", "const backTo=", "addEventListener('popstate'")
    js = """let lv='sector',q='strong',drawn=0;const more={},radio={},$=s=>radio[s]??={checked:false},list=()=>{drawn++;r.isConnected=true},ear={},det=[{open:false},{open:false}],r={id:'i-banks',isConnected:false,open:false,has:[],addEventListener(k,f){ear[k]=f}},
$$=(s,e)=>e.has,rows={sector:{H:{id:'s-h',isConnected:true}},industry:{Banks:r}},G={industry:{Banks:{n:31}},sector:{H:{n:67}}};""" + piece + """
const there=backTo(CASE.b);r.has=det;ear.toggle?.();const out=[there,lv,q,drawn,r.open,det.map(d=>d.open)];"""
    row = {"lv": "industry", "q": "one", "id": "i-banks", "y": 2664, "folds": [False, True]}
    assert said(js, [{"b": row}, {"b": None}, {"b": {**row, "id": "i-gone"}}]) == [[1, "industry", "one", 1, True, [False, True]], [0, "sector", "strong", 0, False, [False, False]], [0, "sector", "strong", 0, False, [False, False]]]
    assert "closest('.se .in a[href]')" in JS and "backTo(history.state?.row);" in JS


def test_a_small_group_says_why_it_has_no_line_and_leaves_no_empty_box():
    piece = "const out=(" + cut("sectors", "o.n<10?`<p class=\"fine full\">", ";\n const month") + ").replace(/<[^>]*>/g,'');"
    got = said(piece, [{"o": {"n": 4}}, {"o": {"n": 4, "ln": [1]}}, {"o": {"n": 6, "ln": [1], "yl": [1]}}, {"o": {"n": 12}}], "const one=false;")
    assert got[0].endswith("is shown and not ranked. No lines over time: they take five companies on their first day.") and got[1].endswith("No line over twelve months: that takes five companies a year ago.")
    assert got[2].endswith("is shown and not ranked.") and got[3] == ""
    assert ".long{--lw:100%;max-block-size:" in CSS


def test_the_words_of_the_maps_scale_weigh_as_much_as_a_square():
    """Household goods stood on "25" at 390 px and on "all 750: 38" at 360 and 412, Oil and gas at 360."""
    assert ".forEach(b=>bx.push(b,b,b));" in JS and "on38[1]<on38[0]?q38-6:q38+17" in JS


# ── a day or a span that every row repeats stands once (S437, the owner's second word) ───────────────────────────────

def test_the_reading_of_the_map_names_the_day_once():
    """"(+14 on 1 Dec)", "(47 of 67 on 1 Dec)" in two rows of one reading."""
    js = cut("sectors", "const mapTip=", "\n") + "const r=mapTip('H'),out=[r.h,...r.r.map(q=>q[1]+' | '+q[2])];"
    before = "const SEC={H:'Healthcare'},M1='1 Dec',day=s=>s,SE='',pt0=v=>'+'+Math.round(v),ptw=v=>'+'+Math.round(v)+' points',pcs=v=>'+'+v+'%',against=v=>'ahead of the middle of all 750',SX=()=>CASE.o;"
    o = {"sp": {"6": [19.1, 10.5]}, "p6": 14.2, "up": [[50, 67], [47, 67]]}
    a, b = said(js, [{"o": o}, {"o": {**o, "p6": None, "up": [[50, 67], [0, 0]]}}], before)
    assert a == ["Healthcare (in brackets: 1 Dec)", "+19 points (+14) | ahead of the middle of all 750 over six months", "50 of 67 (47 of 67) | companies above their 200-day average", "+10.5% | its middle company over six months"]
    assert b[1].startswith("+19 points |") and b[2].startswith("50 of 67 |")


def test_indices_that_all_began_on_one_day_say_it_once_in_the_head():
    js = cut("sectors", "const since=v=>", ";/* a day every row") + ";const out=[same,same?since(its[0][1]):its.map(q=>since(q[1]))];"
    got = said(js, [{"its": [["a", ["A", "2026-06-15"]], ["b", ["B", "2026-06-15"]]]}, {"its": [["a", ["A", "2012-02-21"]], ["b", ["B", "2026-06-15"]]]}, {"its": [["a", ["A", "2026-06-15"]]]}], "const OLDEST='2012-02-21',day=s=>s;")
    assert got == [[True, "2026-06-15"], [False, ["2012 or before", "2026-06-15"]], [False, ["2026-06-15"]]]


def test_a_share_without_a_place_a_month_ago_is_new():
    assert "${SH[x][1]??'new'}" in JS and "[day(M1),x=>SH[x][1],v=>v,1,()=>'new']" in JS and "s[1]==null?'new: it had none'" in JS


# ── S441: the years ───────────────────────────────────────────────────────────

def test_what_the_sector_explained_year_by_year_is_counted_and_2026_is_in_it():
    """"In the years since 2011 it was between 3 and 24 of 100, usually 14" was typed: the range had luck taken out and the middle had not (11), and 2026, over since 31 December, was missing."""
    assert "usually 14" not in HTML + JS
    days = pd.bdate_range("2011-12-30", "2014-12-31")
    rng = np.random.default_rng(1)
    who = [f"S{i}" for i in range(60)]
    group = {s: "abc"[i % 3] for i, s in enumerate(who)}
    pull = {2012: 0.0, 2013: 60.0, 2014: 25.0}         # how far the groups stand apart, year by year
    rows, last = [], pd.Series(100.0, index=who)
    for d in days:
        if d.year in pull:
            last = last * (1 + pd.Series([((i % 3) - 1) * pull[d.year] / 26000 + rng.normal(0, .004) for i in range(60)], index=who))
        rows.append(last)
    px = pd.DataFrame(rows, index=days)
    members = lambda d: set(who)  # noqa: E731
    got = sc.explained_by_year(sc.Moves(px), members, group, first=2012)
    by_hand = {}
    for y in pull:
        a, b = px[px.index.year < y].iloc[-1], px[px.index.year == y].iloc[-1]
        v = np.log(b / a)
        g = v.groupby(v.index.map(group))
        r2 = 1 - sum(((q - q.mean()) ** 2).sum() for _, q in g) / ((v - v.mean()) ** 2).sum()
        by_hand[y] = (1 - (1 - r2) * 59 / 57) * 100
    assert (got["first"], got["last"]) == (2012, 2014)
    assert [got[k] for k in ("low", "middle", "high")] == pytest.approx([min(by_hand.values()), sorted(by_hand.values())[1], max(by_hand.values())], abs=.1)
    assert sc.explained_by_year(sc.Moves(px[:"2014-12-30"]), members, group, first=2012) is None      # the third year is not over: two are no range


def test_the_years_are_told_from_the_figures():
    js = "const put=(k,t)=>said.push(t),said=[],$=()=>({});" + cut("sectors", "const y=HELD.years,each=", "$('#eachp').hidden") + "const out=said;"
    a, b = said(js, [{"HELD": {"years": {"first": 2011, "last": 2027, "low": 3.0, "middle": 10.85, "high": 24.1}}}, {"HELD": {}}])
    assert a == ["In the years 2011 to 2027, counted with the Nifty 500, it was between 3 and 24 of 100, the middle year 11.", "In the years 2011 to 2027, counted with the Nifty 500, the sector explained between 3 and 24 of 100, the middle year 11."]
    assert b == ["", ""]
