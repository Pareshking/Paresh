"""S437 to S442 on Market: spans and repeated days stand once in the head, a reading says what it counts, nothing stands out by a fixed rule, a word that sends the
reader elsewhere is a link. And the finds of 2 January 2027 on that page. Each test fails on the code of that morning."""
from __future__ import annotations

import re
from pathlib import Path

from tests.test_s388_second_reader import cut, said

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "market"
JS, HTML, CSS = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html", "css"))
# what a picture is given is kept in `got`, by its name: [what frame() or picks() got, the row it starts at]
SET = """const got={},$=s=>s,$$=()=>[],frame=(f,o)=>{got[f]=[o,null]},picks=(f,o,i)=>{got[f]=[o,i]},safe=(k,f)=>f(),phone={matches:false},HALO=()=>'',NA='–',DARK='Dark',note=()=>{},put=()=>{},POINT='Point at',
MON=['January','February','March','April','May','June','July','August','September','October','November','December'],ord=n=>n+(n===1?'st':n===2?'nd':n===3?'rd':'th'),VL=()=>'',H=()=>'',T=()=>'',
S=(k,n)=>DATA[k+' '+n],held=S,S0=S,END='2027-01-01',OPENYEAR=2027;
const tell=t=>[t.h,...t.r.map(r=>(r[1]+' '+r[2]).trim())].join(' | ').replace(/\u00a0/g,' ');"""
NUMBERS = (cut("market", "const wide=(", "const apart=(a,d)") + cut("market", "const MK='var(--mkt)'", "const box=(x,y,w,h,s)")
           + cut("market", "const pct1=", "function lines(id,o){") + cut("market", "const pc0=", "/* ======"))
KINDS = cut("market", "function cols(", "/* ---------- panels that hang") + cut("market", "function rows(", "/* the first screen: n in a row")


def told(piece: str, data: dict, want: str, more: str = "") -> list:
    """The pictures of `piece` are set up with the figures `data`; `want` is what is asked of them."""
    return said(NUMBERS + KINDS + more + piece + f";const out={want};", [{"DATA": data}], SET)[0]


# ── S439: the chosen row alone is framed and bold, from the start ─────────────

def test_a_row_is_framed_from_the_start_and_a_press_moves_the_frame():
    """19 pictures of rows had no frame until a finger came; five started at a row that no word explained ("kept 3 years", "−50 to −30%")."""
    got = said(cut("market", "function picks(", "\n/* the colour of the text by its name") + """
      const ears={},s={value:'0',addEventListener:(k,f)=>ears[k]=f},$=()=>s,painted=[],f={_paint(){painted.push(o.draw(300,16).svg)}},frame=(h,q)=>h._paint();let bold=[];
      const o={tip:i=>'row '+i,draw:(w,g,on)=>{bold.push(on);return{svg:'rows<g class="cur"></g>',cur:i=>'frame '+i}}};
      picks(f,o,2);const first=[o.rest,s.value];s.value='4';ears.pointerdown();s.value='1';ears.keyup({key:'Tab'});const out=[first,painted,bold,o.rest,f._on];""", [{}])[0]
    assert got == [["row 2", 2], ['rows<g class="on">frame 2</g><g class="cur"></g>', 'rows<g class="on">frame 4</g><g class="cur"></g>'], [2, 4], "row 4", 4]


def test_every_picture_of_rows_has_a_chosen_row_and_no_name_is_bold_by_itself():
    for piece in ("(o.home==null?frame:(f,q)=>picks(f,q,o.home))", "picks($('#c-flow')", "picks($('#c-size2')", "picks($('#c-size3')", "picks($('#c-bysize')", "picks(f,o,0):frame)($('#c-stuck')"):
        assert piece in JS, piece
    for kind, end in (("function hbar(", "function ranges("), ("function ranges(", "function hang("), ("function rows(", "function standing(")):
        assert "picks($('#'+id)" in cut("market", kind, end) and "called(i===on)" in cut("market", kind, end), kind
    # the names of rows: in bold when chosen. What is left in bold on its own are headings of pictures and figures
    assert "'n','start',nm)" not in JS.replace(cut("market", "function hang(", "\n/* ---------- pieces brought"), "") and "bold(g,y+" not in JS and "bold(g,ny" not in JS and "s+=bold(g,y,k[0])" not in JS
    assert "<b>caught up</b>" not in JS


def test_a_picture_starts_at_its_first_row_or_at_the_one_its_heading_names():
    kept = told(cut("market", "safe('c-kept'", "/* by starting month"), {"R7 by_years_kept": [[n, 25.3, 10.3, -57.1, 320] for n in range(1, 11)]}, "got['#c-kept'][1]")
    assert kept == 0 and "safe('c-back',()=>cols('c-back',{home:0," in JS
    dear = cut("market", "safe('c-dear'", "\n}\nconst pc0")
    rows = [["Nifty 50", 20.6, 22.1, 20.3, 25.8], ["Next 50", 17.3, 22.9, 18.9, 28.7], ["Smallcap 250", 32, 29.1, 19, 34.2]]
    both = [rows[0], ["Next 50", 30, 22.9, 18.9, 28.7], rows[2]]
    for r, home in ((rows, 2), (both, 0)):
        assert told(dear, {"R2c today_on_its_own_range": r}, "got['#c-dear'][1]", "const D={dear:{to:END}};") == home
    five = [[z, *v] for z, v in zip(("Nifty 50", "Next 50", "Midcap 150", "Smallcap 250", "Microcap 250"), ([.3, 5.3, 3, -2], [0, 7, 1, 1], [0, 1, 1, 1], [0, 2, 1, 1], [0, 3, 1, 1]), strict=True)]
    size2 = cut("market", "const SZ=", "/* three pictures") + cut("market", "const t=34,rh=52", "safe('c-size1'") + cut("market", "safe('c-size2'", "safe('c-size3'")
    got = told(size2, {}, "[got['#c-size2'][1],tell(got['#c-size2'][0].tip(5)),tell(got['#c-size2'][0].tip(0))]", "const D={sizes:{against:" + str([[*r, 1, 2, 3, 4] for r in five]) + "},windows:{}};")
    assert got == [5, "Next 50, the last 3 months | +7.0 points against the Nifty Total Market | +2.0% the index itself", "Nifty 50, the last month | +0.3 points against the Nifty Total Market | +1.0% the index itself"]


def test_marks_that_stand_out_are_explained_and_colours_have_their_names():
    """"The last lower bars, in the colour of the text"; two bars of ten strong blue without a word; the strongest blue of the first picture too."""
    assert "in the colour of the text" not in JS and "The colour of the text" not in HTML
    assert "${DARK} bars at the lower end: still under cost" in JS and "Blue bar: the Nifty 500. '+DARK+' bar: gold." in JS
    assert ".bynight{display:none}" in CSS and ".deep .byday{display:none}.deep .bynight{display:inline}" in CSS
    assert "Strong blue: more than half of what was left was lost." in JS and "Strong blue: above their price of then. Paler: below it." in JS
    how = said("const isOpen=()=>open,out='Strongest blue: '+" + cut("market", "(isOpen(LAST)?'this wait'", "+'. <span"), [dict(LAST=0, open=o, deeper=d) for o, d in ((True, 2), (False, 1), (True, 0))])
    assert how == ["Strongest blue: this wait; next: the two of more than four years", "Strongest blue: the last long wait; next: the one of more than four years", "Strongest blue: this wait"]


# ── S438: a reading says what it counts ───────────────────────────────────────

def test_the_reading_of_a_fallen_share_says_what_it_means():
    """"A share down 25%: 26 of 100 fell further" left open whether that is much."""
    def one(worse: int) -> list:
        return told(cut("market", "function mineFig()", "\nfunction mineFigs()") + "\nmineFig()", {"N hundred": [[i + 1, i - 60] for i in range(100)]}, "[tell(got['#c-mine'][0].rest),...[0,20,45,70,99].map(i=>tell(got['#c-mine'][0].tip(i)))]",
                    f"const D={{mine:{{worse:{worse},better:{100 - worse},fell:61,gained:23,middle:-10}}}};")
    assert one(26) == ["A share down 25% is weaker than most | 26 of 100 shares fell further | 74 did better", "Share 1 of 100, lowest first | −60.0% over the last 12 months: among the weakest | 0 of 100 did worse",
                       "Share 21 of 100, lowest first | −40.0% over the last 12 months: weaker than most | 20 of 100 did worse", "Share 46 of 100, lowest first | −15.0% over the last 12 months: about the middle | 45 of 100 did worse",
                       "Share 71 of 100, lowest first | +10.0% over the last 12 months: better than most | 70 of 100 did worse", "Share 100 of 100, lowest first | +39.0% over the last 12 months: among the strongest | 99 of 100 did worse"]
    assert one(12)[0].startswith("A share down 25% is among the weakest |") and one(61)[0].startswith("A share down 25% is better than most |")


def test_readings_name_the_shares_the_index_and_the_day_they_count_from():
    """"170 shares", "points −11.9", "price of the middle one −41.0%", "−3.6% from its record": of what, since when?"""
    kept = told(cut("market", "safe('c-kept'", "/* by starting month"), {"R7 by_years_kept": [[1, 25.3, 10.3, -57.1, 320], [3, 10.8, 45, -48.7, 296]]}, "[0,1].map(i=>tell(got['#c-kept'][0].tip(i)))")
    assert kept == ["One sum, kept 1 year | 25 of 100 starts ended in a loss | +10% the usual result | −57% the worst", "One sum, kept 3 years | 11 of 100 starts ended in a loss | +45% the usual result | −49% the worst"]
    back = told(cut("market", "safe('c-back'", "\n  safe('c-come'"), {"N since_record": [["halved or worse", 130], ["−50 to −30", 170], ["doubled or better", 450]]}, "[0,1,2].map(i=>tell(got['#c-back'][0].tip(i)))", "const D={base:'2024-09-26'},REC='r';")
    assert back == ["Halved or worse since 26 Sep 2024 | 130 of 750 shares", "−50 to −30% since 26 Sep 2024 | 170 of 750 shares", "Doubled or better since 26 Sep 2024 | 450 of 750 shares"]
    come = told(cut("market", "safe('c-come'", "\n}"), {"R6b back_at_the_old_high": [["20 to 30", 40, 71], ["70 or more", 2, 10]]}, "[0,1].map(i=>tell(got['#c-come'][0].tip(i)))")
    assert come == ["20 to 30% below their one-year high | 40 of 100 back at it within one year | 71 within three", "70% or more below their one-year high | 2 of 100 back at it within one year | 10 within three"]
    for words in ("'from the Nifty 500’s record'", "'the Nifty Total Market since '+day(R[0][0],{y:1})", "'companies earned more than a year before'", "'the middle share of these since '+day(D.base,{y:1})", "'points: smaller shares against large'",
                  "'the Nifty 500, from its one-year high'", "'of 100 shares: new one-year highs minus new lows'", "'of the 750 closed at a one-year high'", "'from its best lead over the average share'", "'companies a year ago'", "'price since '+longDay(D.sizes.from)"):
        assert words in JS, words
    assert "['','one year'" in JS and "'its index']" not in cut("market", "safe('c-size2'", "safe('c-size3'")


def test_the_indian_figure_of_a_month_counted_in_part_stands_in_the_reading():
    """The reading and the words under the picture said "in the table"; the nearest table said "not out" (second list, M2)."""
    rows = [["2026-11", 151617, 10560, 162177, -57114], ["2026-12", 12844, 16311, 29155, None]]

    def flow(now: dict) -> list:
        return told(cut("market", "function money()", "\n/* ================= SHARES") + "\nmoney()", {}, "(o=>[got['#c-flow'][1],tell(o.tip(1)),o.how.split('touch another.')[1],o.table.rows[0][4]].map(v=>String(v).replace(/\\u00a0/g,' ').replace(/\\u2060/g,'')))(got['#c-flow'][0])", "const D={flow:" + re.sub("None", "null", str({"rows": rows, "to": "2026-12-31", "now": now})) + "};")
    part = flow({"month": "2026-12", "indian": 25927, "indian_to": "2026-12-30", "whole": 1})
    assert part[0] == "0" and part[1].endswith("| +₹0.26 lakh Cr Indian, in part, to the 30th") and part[3] == "+₹0.26 lakh Cr, in part"
    assert part[2] == " No bar yet for Indian institutions in December: so far only banks, insurers and mutual funds are counted, +₹0.26 lakh Cr to the 30th."
    none = flow({"month": "2026-12", "indian": None, "whole": 1})
    assert none[1].endswith("| not out yet Indian institutions") and none[2] == " No bar yet for Indian institutions in December: their figure is not out yet." and none[3] == "not out"
    assert "in the table" not in cut("market", "function money()", "/* ================= SHARES")


# ── S437: spans as figures, a day every row repeats once in the head ──────────

def test_spans_and_days_stand_in_the_head():
    """The head of the sizes said "months back  1 3 6 12" and "then"; "to November" stood in every row of the strongest; "now" in each of four panels."""
    assert "SPAN=['1M','3M','6M','1Y']" in JS and "months back" not in JS
    assert "T(w-g,20,then,'','end')" in JS and ",'then'," not in JS
    assert "[`To the end of ${lm}`,'100 strongest','Average share','Nifty 500'],[c('12 months',G.table[12]),c('3 months',G.table[3]),c('1 month',G.table[1])" in JS
    assert "now:p1(Y.at(-1)[k])+(k===1?' now':'')" in JS and "?', points against the 750':''" in JS


# ── S441: a year of one day is not where a picture of years opens ─────────────

def test_the_picture_of_years_opens_at_the_last_finished_year():
    rows = [[2025, -18.0, 6.7], [2026, -14.8, -1.0], [2027, -.1, -.1]]
    year = cut("market", "const pickYear=", "\n/* the same day some months before") + "\n" + cut("market", "safe('c-year'", "\n}")
    year = "const IXR=[['2027-01-01',1]];" + year
    got = told(year, {"R8b by_year": rows}, "[got['#c-year'][1],tell(got['#c-year'][0].tip(1)),got['#c-year'][0].n??got['#c-year'][0].rows?.length]")
    assert got == [1, "2026 | −14.8% deepest fall inside the year | −1.0% the whole year", 2]                 # one day of 2027 is no year: it is not drawn yet


# ── S442: words that send the reader elsewhere are links ──────────────────────

def test_the_name_of_another_picture_part_or_page_is_a_link_that_has_a_place():
    """"In the picture of 100 shares above", "“Which sizes led?” below", "the averages above", "to see it above", "our Screener", "The Dashboard's line": none could be pressed."""
    for a in ('<a href="#breadth">the shares above their averages</a>', '<a href="#c-bysize">the picture by size</a>', '<a href="#led">which sizes led</a>', '<a href="#large">the three pictures by size</a>', '<a href="#c-small">the picture of small companies</a>'):
        assert a in HTML, a
    for a in ('<a href="#c-mine">the picture of 100 shares</a>', '<a href="#c-byyear">the picture of the years</a>', '<a href="screener">Screener</a>', '<a href="./#p-strong">The Dashboard’s line</a>'):
        assert a in JS, a
    for k in set(re.findall(r'href=\\?"#([\w-]+)', HTML + JS)) - {"today"}:
        assert f'id="{k}"' in HTML, k
    assert 'id="p-strong"' in (PAGE.parent / "dashboard" / "page.html").read_text(encoding="utf-8")
    words = re.sub(r"<a [^>]*>.*?</a>", "", HTML)
    assert not re.search(r"(?:pictures?|averages)[\w ]* above\b|” below|see it above", words)
    assert "setTimeout(openIt)" in JS                       # pressed again, a fold that was shut opens again


# ── sentences that were right on the day they were written ────────────────────

def test_counts_of_years_and_falls_come_from_the_figures():
    """"ten years, one deep fall", "only three separate five-year stretches", "nearly twice as fast", "The deepest fall was in March 2020" were typed."""
    for typed in ("ten years, one deep fall", "three separate five-year", "twice as fast", "four or five great falls", "when prices were dear"):
        assert typed not in HTML, typed
    small = cut("market", "{const yrs=Math.floor(", "\n  put('smallFell'")
    falls = [{"day": "2008-01-21", "further": -55.6}, {"day": "2020-03-12", "further": -21}, {"day": "2025-02-14", "further": -3.6}]
    got = said("let out='';const put=(k,t)=>out=t;" + small, [dict(END=e, D={"falls": falls + f}) for e, f in (("2027-01-01", []), ("2028-04-03", []), ("2028-04-03", [{"day": "2028-01-10", "further": -30}]))])
    assert got == ["ten years, one deep fall", "twelve years, one deep fall", "twelve years, two deep falls"]
    five = said("let out='';const put=(k,t)=>out=t,yearOf=s=>+s.slice(0,4);" + cut("market", "const apart5=", "put('fiveYears'"), [dict(END=e) for e in ("2027-01-01", "2030-06-01")])
    assert five == [", only three separate five-year stretches", ", only four separate five-year stretches"]
    fast = said("let out='';const put=(k,t)=>out=t;" + cut("market", "{const M=B.market||[],mv=", "\n  put('fiftyMore'"), [dict(B={"market": m}) for m in ([["a", 1, 40, 40], ["b", 1, 42, 44], ["c", 1, 40, 40.2]], [["a", 1, 40, 40]], [])])
    assert fast[0] == "The count above the 50-day average moves 1.9 times as far in a day as the 200-day count, so one day says little." and fast[1:] == ["", ""]
    month = said("const MON=['January','February','March','April'];" + cut("market", "const deepIn=", "\n/* small companies") + "\nconst out=deepIn();", [dict(D={"deep_on": d}) for d in ({"A": "2020-03-23", "B": "2020-03-24"}, {"A": "2020-03-23", "B": "2028-02-01"}, {})])
    assert month == ["the deepest fall was in March 2020; ", "the deepest fall: A in March 2020 and B in February 2028; ", ""]


def test_a_ruinous_fall_of_these_years_is_not_told_as_one_before_2010():
    piece = "const LW=0;let out;const put=(k,t)=>out=t;" + cut("market", "put('tenSure',", "\n  told('the deepest fall").rsplit("});", 1)[0] + ";"
    old = [{"record": "2000-02-21"}, {"record": "2008-01-04"}]
    got = said(piece, [dict(N=old + [{"record": "2024-09-26", "back": None}], ruin=r) for r in (old, [*old, {"record": "2027-03-01"}], [])])
    assert [re.sub(r"<[^>]*>", "", g).split("cases, ")[1].split(".")[0] for g in got] == ["both ruinous ones before 2010", "the ruinous ones from the records of 2000, 2008 and 2027", "none of them ruinous"]


# ── the finds ─────────────────────────────────────────────────────────────────

def test_the_words_above_the_picture_since_2009_are_those_of_the_nifty_500():
    """The picture showed 39 and 84 of the Nifty 500, the heading above it went on saying 38 and 82, of the Nifty Total Market (M1)."""
    words = cut("market", "const B5=B.broad||[]", "\n  put('breadthHead'")
    b = {"broad": [["2024-09-26", 24496.9, 83.6, 63.2], ["2026-01-01", 1, 45.7, 44.6], ["2026-12-01", 1, 50.6, 60.1], ["2027-01-01", 23613, 39, 37]], "band": {"broad": {"200": {"now": 39, "usual": 55.4}, "50": {"now": 37, "usual": 54.2}}}, "to": "2027-01-01"}
    got = said("const P={},put=(k,t)=>P[k]=t.replace(/<[^>]*>/g,''),w0=v=>Math.round(v),is1=v=>w0(v)===1?'is':'are',LATER='?',TOPDAY=1,REC='r',TMN='T',since='s',cLate=late,D={base:'2024-09-26',changed:{month_ago:'2026-12-01',year_ago:'2026-01-01'}};" + words + ";const out=P;", [dict(B=b, END="2027-01-01", late=False), dict(B=b, END="2027-01-04", late=True)])
    assert got[0] == {"head500_200": "Nifty 500: 39 of 100 shares are above their 200-day average. At its highest close it was 84.", "say500_200": "Of the Nifty 500’s shares 39 in 100 are above their 200-day average; 55 is usual since the end of 2009. It was 51 a month ago and 46 a year ago.",
                      "head500_50": "Nifty 500: 37 of 100 shares are above their 50-day average. At its highest close it was 63.", "say500_50": "Of the Nifty 500’s shares 37 in 100 are above their 50-day average; 54 is usual since the end of 2009. It was 60 a month ago and 45 a year ago."}
    assert got[1]["say500_200"].startswith("The last one we have is of 1\u00a0January: 39 of 100 were")
    assert HTML.count('data-of="500"') == 4 and HTML.count('data-of="750"') == 4 and "{per=i.value;turned();breadth();" in JS


def test_the_picture_since_2009_holds_the_day_its_words_name():
    """"84 at the highest close" was the count of the Friday after it."""
    import pandas as pd

    from src.newlook.figures.market import drawn_days
    days = pd.bdate_range("2022-01-03", "2027-01-01")
    count, top = pd.Series(range(len(days)), index=days, dtype=float), pd.Timestamp("2024-09-26")
    assert top in drawn_days(count, top) and top not in drawn_days(count, None) and len(drawn_days(count, top)) == len(drawn_days(count, None)) + 1
    assert drawn_days(count, pd.Timestamp("2024-09-28")).equals(drawn_days(count, None))


def test_a_mark_that_is_missing_is_explained():
    """2010 to 2012 have no upright line for two sizes and a blue figure without a name; 6 and 12 months have no "highest close" (second list, M1 and M3)."""
    assert "for the Nifty 50 and the Next 50 we hold none before ${IXFROM}" in JS and "i===first?'its index':''" in JS
    assert "`The highest close, ${REC}, lies before it.<span" in JS
    assert said(cut("market", "const IXFROM=", "\n") + "const out=IXFROM;", [dict(BY=[[2010, "Nifty 50", 50, 0, 0, 0, 0, None], [2013, "Nifty 50", 50, 0, 0, 0, 0, 6.8], [2010, "All 500", 500, 0, 0, 0, 0, 14.1]])]) == [2013]
    label = said("const out=CASE.q.map(r=>f(r,1,1));", [dict(q=[["20 to 30"], ["70 or more"]])], "const pct1=t=>t+'%',f=" + cut("market", "(r,i,sm)=>sm&&/ or more$/", ",label:'Shares back at") + ";")
    assert label == [[["20 to 30", ""], ["70", "or more"]]]


def test_every_line_and_every_row_of_many_bars_has_its_figures():
    """Eleven pictures had no "Figures", as the other pages give them (M4)."""
    for a, b in (("how:'both pictures share one time axis", "draw(w,g)"), ("safe('c-net'", "safe('c-hilo'"), ("safe('c-hilo'", "safe('c-usual'"), ("safe('c-against'", "safe('c-ind'"), ("safe('c-med'", "\n}"), ("function strong()", "\n}"),
                 ("safe('c-start'", "safe('c-2010'"), ("safe('c-year'", "\n}"), ("safe('c-save'", "const G="), ("safe('c-gold'", "else safe("), ("function mineFig()", "draw(w,g)")):
        assert "table:{head:[" in cut("market", a, b), a


def test_no_finished_year_is_hatched():
    """2026 is over on its last trading day: hatched is the year that runs."""
    year = cut("market", "const yearOf=", "\n/* a year that is not over is drawn") + ";const out=OPENYEAR;"
    assert said(year, [dict(END=e) for e in ("2026-12-30", "2026-12-31", "2027-01-01", "2027-12-31")]) == [2026, 0, 2027, 0]
    assert "p[0]===OPENYEAR?`<rect" in JS and "PAIR.some(p=>p[0]===OPENYEAR)?'Hatched: the year is not over.':''" in JS


def test_each_sentence_on_the_sizes_says_which_of_the_two_is_counted():
    """"Only the large held up in 2026" and, a few screens on, "over twelve months the 250 micro led": the one counts the middle share, the other the index by weight. Both are true only with that word."""
    heads = re.findall(r"`([^`]*(?:held up|did about the same|did better than)[^`]*)`", cut("market", "/* counted by the middle share", "\n"))
    assert len(heads) >= 4 and sum(h.startswith("By the middle share, ") for h in heads) == len(heads), heads
    for key in ("size2Head", "ledAnswer", "ledYear"):
        assert "`By index, " in cut("market", f"put('{key}',!b3" if key == "size2Head" else f"put('{key}',", ");"), key
