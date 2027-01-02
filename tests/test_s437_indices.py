"""S437 to S442 on Indices: figures of two spans stand as figures, a reading says what it counts, nothing stands out by a fixed rule, and a word that sends the reader
elsewhere is a link. And the finds of 2 January 2027 on that page. Each test fails on the code of that morning."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from tests.test_s388_second_reader import cut, said

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "indices"
JS, HTML, CSS = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html", "css"))
COLOURS = "const INK='ink',MK='mk',MP='mp',ML='ml',I2='ink2';"
SMALL = "const p0=(v,u='')=>{if(v==null)return NA;const r=Math.round(v);return(r>0?'+':r<0?'−':'')+Math.abs(r)+u},p1=(v,u='')=>v==null?NA:(Math.abs(v)<.05?'':v>0?'+':'−')+Math.abs(v).toFixed(1)+u;"
TELL = "const tell=t=>[t.h,...t.r.map(r=>(r[1]+' '+r[2]).trim())].join(' | ');"


# ── Quarter by quarter: the words belong to the picture that is shown (I1, I2) ─

def quarters(cases: list[dict]) -> list:
    """What the picture of the quarters says for each choice: [the sentence on oil and metals is hidden, label, how to read it, reading of the last quarter, of the first]"""
    before = COLOURS + SMALL + """let got=null;const box={hidden:null},$=s=>s==='#quarters .why'?box:s,picks=(f,o,i)=>{got=o;start=i},frame=picks,phone={matches:true},qn=d=>d,NA='–',DARK='Dark';let start=null;const
    QE=['2026-06-30','2026-09-30'],E={'Total Market':{all:[[30,20,10,9,740,750],[31,22.9,22,20,743,750]],ex:[[30,20,10,9,620,632],[38,21,26,21,626,632]]},
    'Nifty 1000':{all:[null,[32,23,22,21,989,1000]],ex:[null,[39,23,26,22,856,866]]}},HELD={ern_since:{'Nifty 1000':'2026-10-30'}},full=d=>d;""" + cut("indices", "const theN=", ",went=") + ";" + TELL
    return said(cut("indices", "function drawQ()", "\nlate('c-quart'") + "\ndrawQ();const out=[box.hidden,got.label,got.how,tell(got.tip(1)),tell(got.tip(0))];", cases, before)


def test_the_sentence_on_oil_and_metals_stands_under_its_own_picture_only():
    """On a phone "The sum runs ahead because of oil and metals" stayed under all 32 pictures: also the Nifty 50's, the sales, and without finance."""
    got = quarters([dict(q3=q, what=w, who=h) for q in ("Total Market", "Nifty 1000") for w in (0, 2) for h in ("all", "ex")])
    assert [g[0] for g in got] == [False] + [True] * 7
    assert "a whole year’s profit of the Nifty Total Market" in JS


def test_without_finance_is_said_and_who_is_counted():
    a, b, c = quarters([dict(q3="Total Market", what=0, who="all"), dict(q3="Total Market", what=2, who="ex"), dict(q3="Nifty 1000", what=0, who="all")])
    assert a[3] == "2026-09-30, profit on a year before | +23% the middle company | +31% all added together | 743 of 750 companies counted"
    assert b[3] == "2026-09-30, sales on a year before | +21% the middle company | +26% all added together | 626 of 632 companies outside finance counted"
    assert "financial" not in a[1] and "without its financial companies" in b[1] and "left out of both" in b[2] and "left out" not in a[2]
    assert "stay empty" not in a[2] and "We know the companies of the Nifty 1000 only since 2026-10-30: the last quarter is counted with those of today, the others stay empty." in c[2] and c[4].endswith("we do not know which companies were in it then")
    assert "'Changed'" not in JS


# ── S437: two spans, two figures; a day that every row repeats stands once ────

def test_the_heads_hold_the_spans_as_figures():
    for s in ("<span>Day</span><span>Week</span><span>1M</span><span>3M</span><span>1Y</span>", '<th scope="col">1Y</th><th scope="col">Against the one it picks from</th>'):
        assert s in HTML + JS, s
    for s in ("['1Y',r=>r.m12,pc],['6M',r=>r.m6,pc],['3M',r=>r.m3,pc],['1M',r=>r.m1,pc]", "const M3=['1M','3M','1Y']", "head:['Index','1Y','3M','First public day'"):
        assert s in JS, s
    assert not re.search(r"\['\d+ months?'|<span>(?:Month|Year|3 mo)", JS + HTML)


def test_a_day_that_three_rows_repeat_stands_once_in_the_head():
    """An opened size said "on 1 December" three times under three figures."""
    z = {"now": {"pct_from": {"ten_month_average": 4.3, "average_200_days": 0.04, "one_year_high": None}}, "month_ago": {"pct_from": {"ten_month_average": 7.9, "average_200_days": 7.2, "one_year_high": -1.7}}}
    table = said(cut("indices", "const nowAgo=", "\nfunction openSize") + "const out=nowAgo(z);", [{"z": z}], SMALL + "const NA='–',dNow='1 Jan',d1='1 Dec',lev=v=>v!=null&&Math.abs(v)<.1?'level':p1(v,'%');")[0]
    assert re.findall(r"<th scope=\"col\">([^<]*)", table) == ["1 Jan", "1 Dec"] and table.count("1 Dec") == 1
    assert [re.sub(r"<[^>]*>", " ", r).split("  ")[1:3] for r in table.split("<tr>")[2:]] == [["+4.3%", "+7.9%"], ["level", "+7.2%"], ["–", "−1.7%"]]
    opened = cut("indices", "function openSize(", "\n  yearChart(")
    assert "${nowAgo(z)}" in opened and "`on ${longDay(AGO1)}" not in opened


def test_the_change_of_the_market_stands_once_beside_its_two_styles():
    """"its own change in twelve months; Nifty Total Market −0.9%" stood under both figures."""
    opened = cut("indices", "function openStyle(", "\n  const all=")
    assert "its own change in twelve months" not in opened and """<th scope=\\"col\\">1Y</th>""".replace("\\", "") in opened and opened.count("yT") == 2


# ── S438: a reading says what it counts ───────────────────────────────────────

def test_no_figure_of_a_reading_is_without_words():
    """"an older count" and "not public yet" stood as figures with no words after them; "days were cheaper 17 of 100, on 1 Dec 28": of what?"""
    assert not re.findall(r"\[[^\[\]]*,''\]", cut("indices", "function drawWhole()", "\nconst whole=") + cut("indices", "late('c-falls'", "draw(w,g,on)"))
    piece = cut("indices", "of=v=>v==null", "\n picks($('#c-dear')").rstrip().rstrip(";")
    got = said("const " + piece + ";" + TELL + "const out=S.map(s=>tell(tp(s)));", [{"S": [{"n": "Nifty 50", "k": "a", "pl": [17, 28, 1]}, {"n": "Microcap 250", "k": "b", "pl": [None, 0, None]}]}],
               COLOURS + "const ink=r=>MP,dim=r=>MP,NA='–',d1='1 Dec',d3='1 Oct',since=k=>k==='a'?'April 2021':'May 2021';")[0]
    assert got == ["Nifty 50 | 17 of 100 days since April 2021 were cheaper | 28 of 100 on 1 Dec | 1 of 100 on 1 Oct", "Microcap 250 | no figure now | 0 of 100 on 1 Dec | no figure on 1 Oct"]


def test_the_lead_of_a_style_says_ahead_or_behind_and_of_whom():
    """"Nifty 500 Momentum 50 0.0, Nifty 200 Momentum 30 −5.0": points of what, against whom?"""
    piece = "const tip=" + cut("indices", "i=>({h:day(D[i],{y:1})+', against", ",how:'above the blue line the style") + ";" + TELL + "const out=tell(tip(0));"
    got = said(piece, [{"V": [{"name": "A"}, {"name": "B"}, {"name": "C"}], "A": [[0.04], [-5.02], [1.2]], "D": ["2027-01-01"]}], COLOURS + "const day=d=>d,pt=v=>Math.abs(v).toFixed(1);")[0]
    assert got == "2027-01-01, against the Nifty Total Market | level A | 5.0 points behind B | 1.2 points ahead C"


def test_the_other_readings_have_their_words():
    """the first day of a line is no "0.0% since that day"; "ahead" and "behind" name the index; "public", "counted" and "staying" say what of."""
    for s in ("[null,'here','the line starts']", "'its 200-day average','thin'", "'ahead of'} the Nifty 500 in ${r.led}", "'since its first public day'", "'companies counted'", "'the money of '+mthOf(R[0].month_end)+', staying'",
              "' was not public for the whole year'", "'the middle one of the portfolios'", "' times','on its middle day'", "', counted another way than today'", "'under that lead now'"):
        assert s in JS, s
    for s in ("'too young'", "'not public yet'", "'an older count'", "'its middle day'", "'from it']", "'the measure today'", "'days were cheaper'", "'in the year','sq'"):
        assert s not in JS, s


# ── S439: nothing by a fixed rule ─────────────────────────────────────────────

def test_only_the_chosen_row_is_bold():
    """The readings of six pictures started at a name from the drawing (Total Market, Momentum 30, Smallcap 250, the high of the Nifty 50), and no row was marked at the start."""
    assert not re.search(r"\brest:", JS), "a picture starts at its chosen row, and that is one of its own"
    assert "o.strong" not in JS and "?'v':'n'" not in JS and "r.n,'v')" not in JS
    assert set(re.findall(r"called\(.*?,([^,()]*(?:\[[^\]]*\]\[\d\])?)\)[+)]", JS)) <= {"i===on", "i===P[on][1]", "j===P[on][0]&&i===P[on][1]", "j===P[on][0]"}
    assert not re.search(r"\bframe\([^{]*\{n:[^,]*,near:true", JS), "a picture of rows or columns is drawn by picks, which frames the chosen one"
    assert JS.count("picks(") == 10 and "first:R.findIndex(r=>r.m)" in JS


def test_the_chosen_row_is_framed_from_the_start_and_a_touch_chooses_another():
    js = """const log=[],scrub={value:0,on:{},addEventListener(k,f){this.on[k]=f}},f={_paint(){log.push(['paint',o.rest,o.draw(1,1).svg])}},$=()=>scrub,frame=(f,o)=>log.push(['first',o.rest,o.draw(1,1).svg]),requestAnimationFrame=g=>g();
""" + cut("indices", "function picks(", "\n/* a name in a picture") + """
const o={tip:i=>'row '+i,draw:(w,g,on)=>({svg:'bold'+on+'<g class="cur"></g>',cur:i=>'['+i+']'})};picks(f,o,3);log.push(scrub.value);
scrub.on.pointerdown();scrub.value=2;scrub.on.pointerdown();scrub.on.pointerup();scrub.on.keyup({key:'Tab'});scrub.value=1;scrub.on.keyup({key:'ArrowLeft'});const out=log;"""
    assert said(js, [{"_x": 0}])[0] == [["first", "row 3", 'bold3<g class="on">[3]</g><g class="cur"></g>'], 3, ["paint", "row 2", 'bold2<g class="on">[2]</g><g class="cur"></g>'], ["paint", "row 1", 'bold1<g class="on">[1]</g><g class="cur"></g>']]


def test_the_picture_of_the_price_starts_at_the_size_its_headline_names():
    piece = "let text='';const part=(k,f)=>f(),$=()=>({set textContent(v){text=v}});" + cut("indices", "let lone=0;", "let pickd=") + "const out=[lone,text];"
    use = {k: [1, 9, 5] for k in "abc"}
    size = lambda *pe: {"SIX": [{"n": n, "k": k} for n, k in zip(("Nifty 50", "Midcap 150", "Smallcap 250"), "abc")], "BY": {k: {"pe": p} for k, p in zip("abc", pe)}, "HELD": {"use": use}}  # noqa: E731
    got = said(piece, [size(4, 4, 6), size(6, 4, 6), size(6, 6, 6), size(None, None, None), size(4, 4, 4)], "const num=n=>({1:'one',2:'two',3:'three'})[n],cap=s=>s[0].toUpperCase()+s.slice(1);")
    assert got == [[2, "Of the three sizes, only the Smallcap 250 is dearer than on most of its days."], [1, "Of the three sizes, only the Midcap 150 is cheaper than on most of its days."],
                   [0, "All three sizes are dearer than on most of their days."], [0, "No price to profit has come in yet."], [0, "None of the three sizes is dearer than on most of its days."]]


def test_the_marks_are_named_by_their_looks():
    assert "colour of the text" not in HTML + JS and JS.count("DARK+") + JS.count("${DARK}") == 2 and '<span class="byday">Dark</span><span class="bynight">White</span>, filled' in HTML
    assert "(prefers-color-scheme:dark){.byday{display:none}" in CSS and ".deep .byday{display:none}" in CSS
    assert "<td><b>${p1(HELD.fall" not in JS
    assert "; paler: none" not in JS and '<span class="bynight">Darker</span> blue' in HTML            # on a dark screen the other indices are the darker blue


# ── S441: 2026 is a finished year, and 2027 one of its own that has begun ─────

def test_a_picture_of_years_starts_at_the_last_finished_year():
    """On 1 January 2027 three pictures opened at 2027, a year of one trading day. The running year is told from July on, as in the sentences of this page (told_from)."""
    from src.newlook.figures.indices import told_from
    import pandas as pd
    piece = "const dt=s=>new Date(s+'T00:00Z');" + cut("indices", "const YEAREND=", "\n/* the running year stands in no picture") + ";const out=TOLDYEAR;"
    days = ("2027-01-01", "2027-06-30", "2027-07-01", "2028-01-03")
    assert said(piece, [{"NOW": d, "YEAR": d[:4]} for d in days]) == [2026, 2026, 2027, 2027] == [told_from(pd.Timestamp(d)) for d in days]
    assert said(piece, [{"NOW": "2027-12-31", "YEAR": "2027"}]) == [2027]
    assert JS.count("YR.indexOf(TOLDYEAR)") == 2 and "R.findIndex(r=>+r[0]===TOLDYEAR)" in JS


def test_the_running_year_says_where_it_ends_and_the_best_of_last_year_why_they_are_missing():
    """"2027 to 1 January." stood in the text as half a sentence; and who looks for the five best of 2026 found a picture that ends with 2025."""
    assert JS.count("${YEAR} is not over: it ends here on ${longDay(NOW)}.") == 2 and "put('runyear',YEAREND||YOUNG?'':`${YEAR} is not over" in JS
    piece = "const out=" + cut("indices", "(R.at(-1).led<HELD", ",table:") + ";"
    got = said(piece, [{"R": [{"led": a}], "HELD": {"last_whole": b}} for a, b in ((2025, 2026), (2026, 2026))])
    assert got == [" The best five of 2026 are not here: the year after is not over.", ""]


# ── S442: a word that sends the reader elsewhere is a link ────────────────────

def test_the_other_parts_are_named_by_links():
    """"the 24 of “Do style indices beat the plain one?”", "The 24 above", "the others stand under “All 24”", "Its name stands under the picture"."""
    assert JS.count('<a href="#clever">') == 3 and 'id="clever"' in HTML
    assert not re.search(r"(?:stand|stands) under", JS + HTML) and "of “Do style" not in JS and " above: style" not in JS
    assert "h:o.name+', week to '" in JS
    for target in re.findall(r'href="#([a-z]\w*)"', JS + HTML):
        assert f'id="{target}"' in HTML, target


# ── the finds of 2 January 2027 ───────────────────────────────────────────────

def test_a_column_pressed_after_a_word_sorts_by_its_figures():
    """I4: "bank" typed and "12 months" pressed: +5.2%, +9.0%, +5.4% under an arrow that said "falling", because the best name always stood first."""
    go = cut("indices", "  const go=()=>{", "\n  hd.addEventListener") + cut("indices", "  hd.addEventListener('click'", "\n  bd.addEventListener")
    js = """const R=[['Bank',5.2],['Private Bank',9.0],['PSU Bank',5.4],['IT',-16]],seen=[],row=r=>({_r:r,classList:{contains:()=>false},remove(){}}),TR=R.map(row),bd={append:a=>seen.push(a._r[0])},cols=[['Index',r=>r[0],0,1],['1Y',r=>r[1],0]],
    heads=cols.map(()=>({setAttribute(k,v){this.by=v},i:{}})),$$=()=>heads,$=(q,h)=>h.i,host={},o={};let press;const hd={addEventListener:(k,f)=>press=i=>f({target:{closest:()=>({dataset:{i}})}})};
    let s=1,dr=-1,kind='',word='bank',typed='bank',best=true;const fits=a=>a._r[0]==='Bank'?0:/Bank/.test(a._r[0])?1:9;""" + go + """
    const out=[],now=()=>{out.push([seen.splice(0).join(),heads[1].by])};go();now();press(1);now();press(1);now();"""
    assert said(js, [{"_x": 0}])[0] == [["Bank,Private Bank,PSU Bank", "none"], ["Private Bank,PSU Bank,Bank", "descending"], ["Bank,PSU Bank,Private Bank", "ascending"]]


def test_an_empty_list_says_why_and_offers_the_way_out():
    """I3, I9: with Sizes pressed "bank" gave "none: try fewer letters", which does not help; and a word in other letters, or a full stop, gave "147 indices" as if all fitted."""
    js = """const box={v:'',trim(){},get value(){return word}},f={replaceChildren(t){this.t=t},append(b){this.t+=b.t}},$=q=>q==='#find'?box:f,el=(a,c,t)=>({t,addEventListener(){}}),LL={fit:()=>fit};""" + cut("indices", "const found=n=>", "\n$('#find').addEventListener") + "\nfound(n);const out=f.t;"
    got = said(js, [dict(word=w, n=n, fit=f) for w, n, f in (("bank", 5, 5), ("bank", 1, 5), ("bank", 0, 5), ("bnk", 0, 0), ("z", 0, 0), (".", 147, 147), ("बैंक", 147, 147), ("", 147, 147))])
    assert got == ["5 indices", "1 index", "none here; 5 under All", "none: try fewer letters", "none", "the names are in English letters", "the names are in English letters", "147 indices"]


def test_every_scale_has_figures():
    """I6, second list I2 and I3: the lines of Low volatility ran from +5 to −5 beside a lone "0"; nine pictures of the price had one figure or none."""
    piece = cut("indices", "const stepOf=", "\n") + "const out=v.map(r=>{const s=stepOf(r);return[s,Math.floor(r/s),placesOf(s)]});"
    got = said(piece, [{"v": [.06, .15, .3, .9, 1.4, 3.2, 9, 15, 21, 45, 190, 400]}])[0]
    assert all(2 <= n <= 6 for _, n, _ in got) and [p for s, _, p in got] == [2 if s < .1 or s == .25 else 1 if s < 1 else 0 for s, _, _ in got]
    assert JS.count("stepOf(") == 3 and "gst=stepOf(mx-mn)" in JS


def test_the_words_of_the_record_tell_only_of_changes_that_are_in_it():
    """I5, second list I4, I7 and I8: "Upright lines: the days the count changed. Thin: an older count." stood under 77 records that have neither."""
    draw = "const frame=(f,o)=>{F.o=o},F={replaceChildren(p){F.o={label:p.t,how:''}}},W={},$=q=>q==='#ww'?W:q==='#c-whole'?F:{},el=(a,c,t)=>({t}),five=new Set(['six']),phone={matches:false},WK=[],MO=Array.from({length:180},(_,i)=>`${2012+Math.floor(i/12)}-${String(i%12+1).padStart(2,'0')}-28`),nameOf=k=>'Waves',BY={k:{pe:1}},MEAS=[['pe','Price to profit'],['pb','Price to book'],['dy','Dividend yield']],MK=1,MP=2,tm=(k,v)=>v.toFixed(1),capOf=()=>1e9,useOf=()=>use,full=d=>d,line=z=>z,day=d=>d,T=(x,y,t)=>'{'+t+'}',VL=()=>'|',H=()=>'',X=()=>x=>x,stroke=()=>'',gapPath=()=>'',ticks=()=>'',marksOf=()=>[],tip=()=>'';"
    piece = draw + cut("indices", "const stepOf=", "function drawWhole()") + cut("indices", "function drawWhole()", "\nconst whole=") + "const pickd='k',HELD={rec:{k:{[meas]:rec}},pbuse:{k:use}};drawWhole();const s=F.o.draw?.(400,0).svg||'';const out=[F.o.label,F.o.how,W.textContent,(s.match(/\\|/g)||[]).length,(s.match(/\\{counted[^}]*|\\{and[^}]*/g)||[]).join()];"
    record = lambda month, n: [month, *np.linspace(2, 4, n).tolist()]  # noqa: E731
    old, young, none = (said(piece, [{"meas": "pe", "rec": r, "use": u}])[0] for r, u in ((record(0, 180), [2, 3, 2.5]), (record(120, 60), None), (None, None)))
    assert old[0].endswith("since 2012") and "Upright lines: the days the count changed. Thin: an older count." in old[1] and "days since the last change" in old[1] and old[2].startswith("On 31 March 2021") and old[2].endswith("Compare only between two lines.") and old[3:] == [2, "{counted anew twice"]
    assert young[0].endswith("since 2022") and "counted in today’s way" in young[1] and "Thin" not in young[1] and young[2:] == ["", 0, ""]
    assert none[:3] == ["The exchange gives no price to profit for Waves.", "", ""]
    book, paid, late = (said(piece, [{"meas": m, "rec": r, "use": None}])[0] for m, r in (("pb", record(0, 180)), ("dy", record(0, 180)), ("dy", record(120, 60))))
    assert book[2] == "The count changed on 2023-09-29 and, for the indices of large companies and of finance, on 2024-09-23." and book[3:] == [2, "{counted anew twice"]
    assert paid[2].startswith("The count changed on 31 March 2021, on 9 October") and paid[3:] == [3, "{counted anew,{and twice in October 2026"]
    assert late[2].startswith("The count changed on 9 October and on 27 October 2026.") and late[3:] == [2, "{counted anew twice in October 2026"]


def test_the_edge_of_the_usual_range_is_not_below_it():
    """I8: "21.4 times, usually 21.4 to 30.9. Below its usual range"."""
    piece = "const out=`" + cut("indices", "${/* the same figure twice", ": ${cheaper(k)}.") + "`;"
    got = said(piece, [{"r": {"pe": v}, "u": [21.42, 30.94], "k": ""} for v in (21.38, 21.3, 30.91, 31.2, 25)], "const tm=(k,v)=>v.toFixed(1);")
    assert got == [w + " its usual range" for w in ("At the lower edge of", "Below", "At the upper edge of", "Above", "Inside")]


def test_the_saved_file_says_what_the_page_says():
    """I7: packed in 8,100 steps and then rounded, the last line said 18.5 for 18.55, where the page says 18.6. Rounded before it is packed, each figure comes back as it was."""
    from src.newlook.lib import index_counts as ic
    v = np.array([7.31, 18.55, 64.9, 21.449, 199.95, 18.55])
    lo, hi, text, _ = ic.line((v + 1e-6).round(1))
    back = [lo + (ic.SIGNS.index(text[i]) * 90 + ic.SIGNS.index(text[i + 1])) / 8099 * (hi - lo) for i in range(0, len(text), 2)]
    assert [f"{b:.1f}" for b in back] == ["7.3", "18.6", "64.9", "21.4", "200.0", "18.6"]
    source = (PAGE.parents[3] / "src" / "newlook" / "figures" / "indices.py").read_text(encoding="utf-8")
    assert "ic.line((weekly[k] + 1e-6).round(1).to_numpy())" in source and "q(nm(x[0]))" in JS


def test_all_six_sizes_have_the_line_on_finance_and_the_place_of_words_is_kept():
    """Second list I9, I10: the line stood for two of six sizes and no word said why; the picture of the price moved by a line at every choice."""
    assert "'no figure','we hold the weights of the Nifty 50, the Nifty 500 and the Nifty Total Market only'" in JS
    assert ".viz>.fine{padding-inline:var(--gut)}#got{flex-basis:100%;min-block-size:1.45em}" in CSS and "min-block-size:3.9rem" in CSS and "[null,'no usual range','before three years of days']" in JS


def test_no_sentence_is_right_only_for_the_day_it_was_written():
    """"That rests on two great falls" would be wrong after a third one; it stands only while the years since 2013 had a smaller one."""
    assert "two great falls" not in JS
    assert "The exchange changed how it counts each of them. Before April 2021" not in HTML            # it stood under records that are counted in one way
    piece = "const out=`" + cut("indices", "${Math.round(f.stay_late)===", "By days the deepest since 2013") + "`;"
    got = said(piece, [{"f": {"stay": -61, "stay_late": v, "rule_late": -22}} for v in (-30, -61.2)], "const u=v=>Math.abs(Math.round(v))+'%';")
    assert got == ["The great falls came before 2013: since then it was 22% against 30%. ", ""]


def test_the_middle_share_beside_an_index_says_why_the_two_differ():
    """"The Microcap 250 gained 7.7%" above "only the large held up" of Market: the index counts by size, the middle share counts each company once."""
    assert "textContent=`In an index the largest companies count most. ${side(q[0])===side(far.d.year)?'The':'But the'} middle share of the ${far.n}" in JS
