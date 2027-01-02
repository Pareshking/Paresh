"""S437, S438, S439, S441 and S442 (owner, 2 January 2027) on Dashboard, Actions and Guide: a span stands as a figure, a reading beside a picture says what it counts,
nothing is picked out by a fixed rule, a day says its year once it could be read as this year's, and words that send one elsewhere are links."""
import re

import pandas as pd
import pytest

import tests.test_s388_second_reader as second
from tests.test_s388_second_reader import cut, said

MINE = ("dashboard", "actions", "guide")


def script(page: str) -> str:
    return (second.PAGES / page / "page.js").read_text(encoding="utf-8")


# ── S438: what a reading counts ───────────────────────────────────────────────

@pytest.mark.parametrize("page", MINE)
def test_below_its_high_says_which_high(page):
    assert not re.search(r"'(?:B|b)elow its high'|'its high'", script(page))


@pytest.mark.parametrize("page, words", [
    ("dashboard", ["since ${dayY(L.start)}`,r:", "'the portfolio, up to this step'", "'of the portfolio\\u2019s money'", "'profit against a year ago'", ", of the 50 strongest`", "'times a year\\u2019s profit'",
                   ", below its own record`", ", behind its best lead`"]),
    ("actions", ["'place tonight'", "', its place'", "'those that left'", "'those that came in'", "'Climbed in':'Fell out'"]),
    ("guide", ["from 100 a year before`", "`from its ${RU.buy}-day average`", "'against the average of all'", "RU.keep+'-day average'],[", "'rose in this time'"])])
def test_a_reading_says_what_it_counts(page, words):
    assert [w for w in words if w not in script(page)] == []


def test_a_dot_without_a_ring_has_its_word():
    assert "A dot without a ring: it did not pass the filters then." in script("actions")


# ── S437: spans as figures ────────────────────────────────────────────────────

def test_spans_stand_as_figures_in_tables():
    assert not re.search(r'<th scope="col">\d+(?:\\u00a0| )months</th>', script("dashboard")) and '<th scope="col">1Y</th>' in script("dashboard")
    assert "in three months, " not in script("actions")
    assert re.search(r'id="t-come">.*?<th scope="col">3M</th><th scope="col">6M</th>', script("actions"))


def test_a_date_that_every_row_shares_stands_once_in_the_head():
    """The owner, 10:09: "3rd on 1 Dec", "59th on 1 Dec": the head says it once, a newcomer without a place that day says "new"."""
    js, css = script("actions"), (second.PAGES / "dashboard" / "page.css").read_text(encoding="utf-8")
    assert '<th scope="col">Place</th><th scope="col">${day(L.days.at(-1))}</th>' in js and "${asNew(q.was)}</td>" in js
    assert "head:['Share','Place',...(WASN?[MONTH.replace('on ','')]:[])" in js and "q.was+' '+MONTH.replace(" not in js
    assert said(re.search(r"^const asNew=.*$", js, re.M)[0] + "const out=[ago(null),'41st'].map(asNew);", [{}], "const ago=v=>v==null?'did not pass':v;") == [["new", "41st"]]
    phone = css[css.index("@media (max-width:47.99em){\n  /* a closed row"):]
    assert ".row .c-move small:not(.nw){display:none}" in phone and ".row.hd{display:none}" not in phone        # "this month" once, over the rows


# ── S439: nothing picked out by a fixed rule ──────────────────────────────────

def test_the_cloud_of_the_guide_starts_at_the_first_place():
    assert "rest:tipC(0)," in script("guide") and ", an example, stood at ${" in script("guide")


# ── S441: the year of a day ───────────────────────────────────────────────────

def test_a_day_says_its_year_once_it_could_be_read_as_this_years():
    piece = cut("dashboard", "const dayY=", "\nconst mY=") + "const out=[dayY('2026-09-30'),dayY('2026-11-02')].map(s=>s.replace(/\\u00a0/g,' '));"
    dt = "const dt=s=>new Date(s+'T00:00:00Z'),day=(s,o={})=>{const d=dt(s);return d.getUTCDate()+' '+MON[d.getUTCMonth()].slice(0,3)+(o.y?' '+d.getUTCFullYear():'')};"
    got = said(piece, [dict(D=dict(as_of=d)) for d in ("2027-01-01", "2027-08-02", "2027-10-01", "2028-01-03")], "const MON=['January','February','March','April','May','June','July','August','September','October','November','December'];" + dt)
    assert got == [["30 Sep", "2 Nov"], ["30 Sep 2026", "2 Nov"], ["30 Sep 2026", "2 Nov 2026"], ["30 Sep 2026", "2 Nov 2026"]]


def test_the_months_before_say_their_year_when_it_is_over():
    js = script("dashboard")
    assert "${y<+D.as_of.slice(0,4)?' '+y:''} they ${did(q.year_before_crore)}" in js        # in January: "From January to November 2026 they sold"
    assert " so far in ${H50.running[0]}" not in js        # the count ends in November: read in January, "so far" would be wrong


def test_the_guide_says_the_year_of_the_first_live_day():
    assert "day(D.record.since)" not in script("guide") and "BEGAN=D.record.since?firstM(D.record.since):" in script("guide") and "s0=`since ${BEGAN}`" in script("guide")      # firstM: the month with its year


# ── S442: links ───────────────────────────────────────────────────────────────

@pytest.mark.parametrize("page, links", [
    ("dashboard", ["'dates')}\">all are on Actions</a>"]),
    ("actions", [">The Screener’s place</a>", "<a href=\"watchlist#mine\">your watchlist</a>"]),
    ("guide", ['<a href="#note">The whole note</a>', '<a href="${PO}#months">Portfolio’s table</a>', '<a href="${PO}#four">on Portfolio</a>', '<a href="${DA}#split">Data shows it</a>',
               '<a href="${SC}">the Screener’s column</a>', '<a href="${WL}#mine">copy your watchlist</a>'])])
def test_words_that_send_one_elsewhere_are_links(page, links):
    assert [w for w in links if w not in script(page)] == []


def test_the_parts_the_links_lead_to_are_there():
    assert 'id="note"' in (second.PAGES / "guide" / "page.html").read_text(encoding="utf-8")
    assert "ask('four'" in script("portfolio") and 'id="months"' in script("portfolio") and "split" in script("data")
    assert 'id="mine"' in (second.PAGES / "watchlist" / "page.html").read_text(encoding="utf-8")


# ── the finds ─────────────────────────────────────────────────────────────────

STEPS = """const LINES=[],T=(x,y,t,c,a='start')=>{LINES.push([x,y,t.replace(/<[^>]*>/g,''),a]);return''},H=()=>'',HALO=()=>'',ring=()=>'',sg=v=>v.toFixed(1)+'%',pp=q=>(q<0?'\\u2212':'+')+Math.abs(q).toFixed(2),
co=s=>({z:s}),n=R.length,N=n-1,tot=R.at(-1)[3],best=R.slice(0,3);"""


@pytest.mark.parametrize("width", [360, 390])
def test_no_name_of_the_steps_lies_on_another_nor_on_a_bar(width):
    """Nifty 1000, January 2027: "Steel Strips +0.43" and "Welspun Living −0.11" ran together; Smaller companies: "the month" stood across the grey bar."""
    piece = "const X={" + cut("dashboard", "draw(w,g){const sm=w<560,h=sm?336:404", "return{h,svg:s,pts,top:0") + "return{x,y,cw}}};const G=X.draw(w,16),out={text:LINES,bars:R.map((q,i)=>[G.x(i)+1,G.y(Math.max(q[2],q[3])),G.x(i)+G.cw-1,G.y(Math.min(q[2],q[3]))])};"
    def rows(points):
        at, out = 0.0, []
        for name, p in points:
            out.append([name, p, at, round(at + p, 4)])
            at = round(at + p, 4)
        return out
    thousand = [("Steel Strips", .43), ("Standard Eng.", .19), ("Madhya Bharat", .11), *[(f"a{i}", p) for i, p in enumerate((.07, .06, .04, .03, .03, .02, .01, .01, 0, -.02, -.05, -.06, -.06, -.06))],
                ("Sansera", -.06), ("Welspun Living", -.11), ("Sai Life", -.13), ("COSTS", -.06)]
    small = [("Syncom", .25), ("Fine Organic", .19), ("Alembic Pharma", .16), *[(f"a{i}", p) for i, p in enumerate((.15, .14, .12, .1, .09, .06, .04, .02, .01, 0, 0, -.01, -.03, -.06))],
             ("Kabra", -.08), ("Manaksia Steels", -.24), ("Shukra", -.40), ("COSTS", -.25)]
    for got in said(piece, [dict(w=width, R=rows(r)) for r in (thousand, small)], STEPS):
        boxes = []
        for x, y, t, a in got["text"]:
            if re.fullmatch(r"[+−]?\d+", t):
                continue        # the scale
            wide = len(t) * 6.9
            boxes.append((x - wide if a == "end" else x, y - 11, x if a == "end" else x + wide, y + 2, t))
        over = [(p[4], q[4]) for i, p in enumerate(boxes) for q in boxes[i + 1:] if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]]
        assert over == []
        month = next(b for b in boxes if b[4] == "the month")
        assert [b for b in got["bars"] if b[0] < month[2] and b[2] > month[0] and b[1] < month[3] and b[3] > month[1]] == []


def test_a_rise_of_four_hundredths_is_a_rise():
    """Gland Pharma, 1 January 2027: +0.04%, printed 0.0%. Dashboard said 11 of the 20 are up, Portfolio 12."""
    from src.newlook.figures.dashboard import up_and_down
    table = pd.DataFrame({"Symbol": ["A", "B", "C", "D"], "MTD %": [.0004, -.02, 0.0, None]})
    assert up_and_down(table, ["A", "B", "C", "D", "GONE"]) == {"up": 1, "down": 1}


def test_change_your_list_brings_its_box_into_sight():
    assert re.search(r"EDIT=true;BAD=\[\];NOTE='';GONE=null;own\(\);stand\(\);seen\('#mytext'\)", script("actions"))


def test_an_own_share_has_the_place_it_has_in_the_plan():
    """Shyam Metalics was 124th in the plan and 123rd under Yours: the plan counts a share the list holds under its 50-day average, Yours did not. The
    place is the plan's alone: LOOSE, which only the reader holds, does not pass both filters and moves nobody (decided on 2 January 2027)."""
    js = script("actions")
    part = re.search(r"^const room20=.*$", js, re.M)[0] + re.search(r"^const now=.*$", js, re.M)[0]
    everyone = [dict(s="A", r=1, f=7, b=1), dict(s="HELD", r=2, f=6, b=1), dict(s="LOOSE", r=3, f=6, b=1), dict(s="MINE", r=4, f=7, b=1)]
    got = said(part + "const out=now(U750[3]).p;", [dict(U750=everyone, MINE=[dict(s="MINE")], RULE=dict(place=90, price=20), F=dict(lists=dict(total_market=dict(stay=[dict(s="HELD")], out=[])))),
                                                    dict(U750=everyone, MINE=[dict(s="MINE"), dict(s="LOOSE")], RULE=dict(place=90, price=20), F={})])
    assert got == [3, 2]


def test_what_is_typed_and_not_kept_is_said():
    """"Titan 0" was kept as a share without a number, and a price of −5 as 5, both without a word; a file that cannot be read was answered with how to type a line."""
    js = script("actions")
    assert "if(f.u&&q===0){bad.push([p,`no shares; write how many, or only ${f.u.s}`]);return}" in js
    assert "w.textContent=bad?'Not kept: a price is a number over 0.':''" in js and "m.price=good?+v:null" in js
    assert "${/what you hold is unchanged$/.test(BAD[0][1])?'.':'. Write the exchange’s symbol" in js


def test_what_one_has_opened_stays_open():
    assert "$$('main details[open][id]').map(d=>d.id);listKeep(i.value);show(i.value);was.forEach(" in script("actions")
    assert "if(opened.has(h.s)){r.classList.add('open');op.setAttribute('aria-expanded',true)}" in script("dashboard")


def test_the_way_to_portfolio_lands_on_a_part_that_list_has():
    assert "#${TM?'shares':'h20-'+LIST}" in script("actions") and 'id="h20-${id}"' in script("portfolio")


def test_a_limit_of_a_year_ago_says_its_year():
    line = re.search(r"^const yearAgo=.*$", script("actions"), re.M)[0]
    got = said(line + "const out=yearAgo;", [dict(NOW=d) for d in ("2027-01-01", "2027-10-04", "2027-11-02", "2028-01-03")])
    assert got == ["2026-03", "2026-12", "2027-01", "2027-03"]        # "since 11 Dec" of 2026 says its year from November 2027 on
