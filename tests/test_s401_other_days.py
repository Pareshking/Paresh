"""S401: the pages on other days than the evening of 31 December 2026 they were built on: the first days of January, a day with late prices, the evening
of a check, the day of the trades, a file that is missing, old or empty, and a list that almost nothing passes. As in test_s388_second_reader.py the
sentences are cut out of the pages' own scripts and run as they stand there."""
from __future__ import annotations

import re

import pandas as pd

from tests.test_s388_page_faults_b import PICTURE, PLAIN, _steps
from tests.test_s388_second_reader import PAGES, cut, said


# ── the first evenings of January 2027 ────────────────────────────────────────

def test_the_first_january_is_told_with_its_year_when_another_has_come():
    """On 4 January 2027 the page asked "What has it made since 1 January?" over the months of 2026."""
    piece = cut("portfolio", "const aged=", "\n") + "\nconst out=[" + ",".join("`" + cut("portfolio", a, b) + "`" for a, b in (
        ("What has it made since ", "</p>"), ("${MNY(M0[0][0])} counts", ", the day"))) + "," + cut("portfolio", "'0% is the highest close", "+' in the left") + "];"
    stub = "const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],MNY=s=>MN(s)+(YR4(s)===YR4(END)?'':' '+YR4(s)),M0=[['2026-01']],F={first:'2026-01-01'};"
    then, now = [[t.replace("\u00a0", " ") for t in g] for g in said(piece, [dict(END="2026-12-31"), dict(END="2027-01-04")], stub)]
    assert then == ["What has it made since 1 January?", "January counts from the close of 1 January", "0% is the highest close so far, counted from 1 January"]
    assert now == ["What has it made since 1 January 2026?", "January 2026 counts from the close of 1 January 2026", "0% is the highest close so far, counted from 1 January 2026"]


def test_whole_percent_are_rounded_not_cut_off():
    """The four years before made 27.7%: the first screen said 27%, the sentence further down 28%."""
    piece = cut("portfolio", "const two=", ",region=") + ";const B={four_years:[27.7,60.6]},IX='';const out=" + cut("portfolio", "two(B.four_years[0]", ":'<p class")
    assert [t in said(piece + ";", [{}], "const pc=(v,p=1)=>v==null?NA:sg(v,p),LI='',MKI='';")[0] for t in (">+28%<", ">+61%<")] == [True, True]


def test_the_new_rules_have_decided_once_their_first_check_is_past():
    piece = "const out=`" + cut("actions", "They ${NOW>=", " ${F.calendar.new_rules[0].slice") + "`;"
    stub = "const F={calendar:{new_rules:['2026-12-30','2026-12-31']}};"
    before, on, after = [t.replace("\u00a0", " ") for t in said(piece, [dict(NOW=d) for d in ("2026-12-29", "2026-12-30", "2027-01-04")], stub)]
    assert before == "They decide for the first time at the check of 30 December"
    assert on == after == "They decided for the first time at the check of 30 December"


def test_a_month_of_loss_is_not_called_usual_by_the_months_of_gain():
    piece = cut("dashboard", "const leaves=", "\n") + "\n" + cut("dashboard", "function steps(v,k,L){", "/* ---------- the 20 as beads") + \
        f";steps({{M:'January',Mo:'January'}},'total_market',L);const out=[T_.stepHead,T_.stepUsual{PLAIN}];"
    stub = PICTURE.replace("D={ages:{}}", "D={asked:{}}") + "const WAY={step_usual:{months:33,best_three_pct:97}},bestThree=()=>'about all of it',LATER='';"
    gain, loss, level, first = said(piece, [dict(_steps(*v), DAYS=n) for v, n in (
        ((1.07, 0.68, 0.2, -0.1, -0.4), 21), ((0.4, 0.2, 0.1, -0.5, -0.9), 21), ((0.9, 0.2, 0.1, -0.3, -0.8), 21), ((1.07, 0.68, 0.2, -0.1, -0.4), 1))], stub)
    of = " the 33 past months since 2010 with a gain of 2% to 4%, the best three of 20 made about all of it"
    assert "gain" in gain[0] and "It is usual: in" + of in gain[1]
    assert "lost" in loss[0] and "Gains are like that too: in" + of in loss[1] and "usual" not in loss[1]
    assert "cancelled out" in level[0] and ". In" + of in level[1]
    assert "one day, not a pattern" in first[1] and "past months" not in first[1]      # a month of one trading day is not set beside whole months


def test_nought_points_have_no_minus():
    piece = "const " + cut("market", "lead=v=>", "\n").rstrip().rstrip(";") + ";const out=[-.04,0,.04,-.06,1.23].map(lead);"
    assert said(piece, [{}])[0] == ["0.0", "0.0", "0.0", "\u22120.1", "+1.2"]


def test_a_picture_that_has_no_room_draws_no_bar_narrower_than_nought():
    """The bars of savings are drawn once before their column has its width."""
    piece = "let PIC;const Y=[['a quarter',25],['half',50],['all',100]].map(([t,p])=>({t,p,lost:p/2})),$=()=>0,frame=(b,o)=>{PIC=o},T=()=>'';" + \
        cut("dashboard", "frame($('#c-save')", "\n}\n") + "const out=PIC.draw(106,0).svg;"
    assert 'width="-' not in said(piece, [{}])[0]


# ── the night ─────────────────────────────────────────────────────────────────

def test_every_practice_portfolio_is_in_the_name_of_portfolios_figures():
    """Their files are written when the first month is recorded: five on 1 January 2027, three on 1 February. A file the page reads and does not
    name makes the night leave the whole page out (scripts/newlook_night.py), and the site makes it itself."""
    from src.engine.track_record import SHADOWS
    from src.newlook.figures import portfolio
    assert len(SHADOWS) >= 9 and {s.ledger_path.name for s in SHADOWS.values()} <= set(portfolio.FILES)


def test_a_count_that_ends_in_a_five_is_a_whole_number():
    """1 January 2027, made up: "Today 45.01 of the 750 shares are at a one-year low". A figure that ends in a five is sent a hair above it (to_show)."""
    from src.newlook.lib import market_figures as mf
    lows = mf.usual(pd.Series([15.0] * 9 + [45.0], index=pd.date_range("2026-12-18", periods=10)), 0)
    stubs = "const T={},put=(k,t)=>{T[k]=t},$=()=>BOX,BOX={},f1=(k,x)=>x,ico=()=>'',LATER='';"
    D = dict(dots=dict(v={"of": 750, "middle": -22.6, "usual_middle": -18, "lo": -30, "hi": -8, "as_far_on_pct_of_days": 30, "since": "2021-10"}),
             above200=None, lows=lows, fear=None, ways12=dict(middle_share_pct=None), breadth_to="2026-12-27")
    piece = cut("dashboard", "const oneDay=", "\nfunction usual(v,on){") + cut("dashboard", "\nfunction usual(v,on){", "/* ---------- sizes:") + f";usual({{asOf:'2026-12-27'}},null);const out=T.usualOne{PLAIN};"
    assert said(piece, [dict(D=D)], stubs)[0].startswith("Today 45 of the 750 shares are at a one-year low, against 15 on a usual day")


# ── the same prices at another hour ───────────────────────────────────────────

def _actions_says(now: str) -> dict:
    """What Actions says over the closes of 4 January 2027, read at `now` (Indian time)."""
    clock = f"const F_=Date.parse('{now}:00+05:30'),Date0=Date;Date=class extends Date0{{constructor(...a){{a.length?super(...a):super(F_)}}static now(){{return F_}}}};"
    stub = "const AV='200-day average',RULE={place:90,price:20,average:200},NOW='2027-01-04',OVER='',AFTER=false,CHECK=false,PLAN={out:[],come:[],ins:Array(20).fill({})},L={check:'2027-01-28'},when=()=>'on 28 January',isPast=()=>false,nn=num,fn=x=>x;"
    piece = clock + stub + cut("actions", "const EVE=", "\n") + cut("actions", "const headline=", "const intro=") + "const out=(headline()+' '+byRule()).replace(/<[^>]*>/g,'');Date=Date0;"
    return said(piece, [{}])[0].replace("\u00a0", " ")


def test_tonight_is_only_said_in_the_evening_of_those_closes():
    """On the Monday night without Monday's closes, and on a Tuesday morning, the page spoke of "Fri 1 Jan, tonight" and of what is "decided tonight"."""
    for now in ("2027-01-04T21:30", "2027-01-05T00:20"):
        assert _actions_says(now).startswith("None of the 20 is past its selling limit. It is decided on 28 January. By the closes of 4 January, tonight’s.")
    for now in ("2027-01-05T08:30", "2027-01-05T23:59", "2027-01-09T12:00"):
        assert _actions_says(now).startswith("None of the 20 is past its selling limit. It is decided on 28 January. By the closes of 4 January. A share leaves if")
    script = (PAGES / "actions" / "page.js").read_text(encoding="utf-8")
    bare = re.sub(r"/\*.*?\*/", "", script, flags=re.S)
    unasked = [bare[max(0, m.start() - 60):m.end() + 12] for m in re.finditer("[Tt]onight", bare) if "EVE" not in bare[max(0, m.start() - 90):m.start()]]
    assert [t for t in unasked if not any(k in t for k in ('id="tonight"', "#tonight", "cannot be shown tonight", "Worked out tonight"))] == []


def test_the_random_lists_say_to_which_day_they_were_counted():
    """Counted once a month: on 4 January to 30 November, +3.9% for the list, beside +1.9% on the first screen."""
    piece = cut("portfolio", "const read=i=>({h:NMS[i]", "\n") + "const out=read(5).h;"
    stub = "const B={live_to:'2026-11-30'},NMS=['','','','','','Since 30 September 2026'],BT=Array(6).fill('beat about 7 in 10'),R=Array(6).fill([0,0,0,0,0,0,0,0]),K=[],KEY={},YO='';"
    assert said(piece, [dict(END="2027-01-04"), dict(END="2026-11-30")], stub) == [
        "Since 30 Sep 2026, live, to 30\u00a0Nov: beat about 7 in 10 random portfolios", "Since 30 Sep 2026, live: beat about 7 in 10 random portfolios"]


# ── the evening the pages go live: Saturday 2 January 2027 ────────────────────

def test_the_first_session_of_a_year_can_be_a_fall():
    """Indices said "-1.0% in the year, 0.0% deepest fall" on 1 January 2027; Market said -1.0% for the same."""
    from src.newlook.lib import index_counts, index_past
    s = pd.Series([100.0, 110, 99, 121, 119.79], index=pd.to_datetime(["2025-12-31", "2026-03-02", "2026-06-01", "2026-12-31", "2027-01-01"]))
    years = index_counts.size_years(s.to_frame("nifty_500"), (("Nifty 500", "nifty_500"),), s.index[-1], 2026)["Nifty 500"]
    assert [[round(v, 1) for v in y] for y in years.values()] == [[21.0, -10.0], [-1.0, -1.0]]
    assert [[y, a, b] for y, a, b in index_past.by_year(s, 2026)["rows"]] == [[2026, -10.0, 21.0], [2027, -1.0, -1.0]]


def test_on_a_weekend_the_closes_of_friday_are_not_todays():
    """Saturday 2 January 2027, the evening the pages go live: "Today 45 of the 750 shares are at a one-year low", "If it were decided today"."""
    hours = ["2027-01-01T20:15", "2027-01-02T05:59", "2027-01-02T06:00", "2027-01-02T20:15", "2027-01-03T12:00", "2027-01-04T10:00", "2027-01-01T00:10"]
    assert said("const out=NIGHTOF('2027-01-01',now);", [dict(now=h) for h in hours]) == [True, True, False, False, False, False, False]
    dash, folio = [(PAGES / p / "page.js").read_text(encoding="utf-8") for p in ("dashboard", "portfolio")]
    assert "v.old=v.late||!NIGHTOF(v.asOf,v.now)" in dash and "usual(v,on)" in dash and "const on=v.old?longDay(v.asOf):null;" in dash
    day = "const DAYEND=" + cut("portfolio", "const DAYEND=", ";\n").split("=", 1)[1] + ";const out=DAYEND.replace(/\\u00a0/g,' ');"
    assert said("const NIGHTOF=()=>same;" + day, [dict(END="2027-01-29", same=True), dict(END="2027-01-29", same=False)]) == ["today’s close", "the close of 29 January"]
    assert not re.search(r"bought at today’s close|kept at today’s close|The check of today", folio)


def test_a_result_of_the_last_close_has_its_day_not_today():
    """A stock page is made at night and read through the weekend: a result of Friday was "Reported today" on Sunday."""
    from tests.test_s404_stock_figures import said as stock
    assert stock(reported="2026-12-29")["when"][0] == ["Reported", "29 December, 1 day ago"]
    assert stock(reported="2026-12-30")["when"][0] == ["Reported", "30 December, the day of these prices"]


# ── late prices ───────────────────────────────────────────────────────────────

def test_late_prices_are_counted_in_words_on_every_page():
    """"1 trading day late" on Indices and Sectors, "one trading day late" on the others."""
    for page in ("indices", "sectors"):
        text = (PAGES / page / "page.js").read_text(encoding="utf-8")
        assert "`, ${num(LATE)} trading day${LATE>1?'s':''} late`" in text, page


# ── the evening of a check, and the day of the trades ─────────────────────────

def test_a_change_made_by_the_new_rules_is_not_set_against_them():
    """28 January 2027: "Two of the 20 changed on 31 Dec. Under the rules from January 2027 usually about five would have": they were made by them."""
    piece = "const out=`" + cut("dashboard", "${WAY?`${C.on>=N[1]", "`);").split(":`${LATER}", maxsplit=1)[0] + ":''}`;"
    stub = "const N=['2026-12-30','2026-12-31'],WAY={change:{usual:5,half:[3,6]}},between=([a,b])=>`between ${num(a)} and ${num(b)}`;"
    assert said(piece, [dict(C={"on": "2026-12-01"}, k="total_market"), dict(C={"on": "2026-12-31"}, k="total_market")], stub) == [
        "Under the rules from January 2027 usually about five would have, between three and six in half of all checks, on past prices.",
        "Usually it is about five, between three and six in half of all checks, on past prices."]


def test_a_list_that_did_not_move_did_not_rise():
    """"An ordinary few days. The list rose 0.0%." How far it moved stands over the scale as a figure (S436); a fall of under 3% is as ordinary as the market's."""
    piece = "const f1=(k,t)=>t,r1=v=>+v.toFixed(1),LISTS={t:{}},k='t';" + cut("dashboard", "const lf=v.listFour==null", "const tail=") + ";const out=list;"
    assert said(piece, [dict(v=dict(listFour=x, four_=-1.0)) for x in (0.02, -0.02, 0.3, -0.3)]) == [
        "The portfolio stood still.", "The portfolio stood still.", "", "On the same scale the portfolio\u2019s fall is ordinary too."]


def test_a_share_a_hair_inside_its_line_has_some_room_and_is_not_past_it():
    """29 January 2027: 19.98% below its high, Sigma "can fall 0.0%", and Dashboard counted it among those "20% or more down"; no share would leave."""
    piece = "const " + cut("actions", "least=v=>", ";\n") + ";const out=[0.02,0.06,2.34,null].map(least);"
    assert said(piece, [{}])[0][:3] == ["less than 0.1%", "0.1%", "2.3%"]
    held = [dict(hi=-20, st="stay"), dict(hi=-20.02, st="sell"), dict(hi=-20, st="sell"), dict(hi=-3, st="stay")]
    assert said("const " + cut("dashboard", "low=L.h.filter(h=>h.hi<-20", "/*") + ";const out=low;", [dict(L=dict(h=held))]) == [2]
    assert "NEAR[1]<.05?'less than 0.1'" in (PAGES / "portfolio" / "page.js").read_text(encoding="utf-8")


def test_a_month_is_finished_on_its_last_evening():
    """29 January 2027, the last session: "Three live months are finished and a fourth is running"; Portfolio: "one of four finished months"."""
    piece = "const " + cut("dashboard", "c=L.month.whole&&", "/* on its last evening") + ";const out=[c.finished,c.running];"
    done = dict(finished=3, running=1)
    assert said(piece, [dict(L=dict(month=dict(whole=w), done=done)) for w in (False, True)] + [dict(L=dict(month=dict(whole=True), done=dict(finished=4, running=0)))]) == [[3, 1], [4, 0], [4, 0]]


def test_the_month_before_the_running_one_keeps_its_line_without_the_indian_figure():
    """4 January 2027, Market's table of who bought and sold: "January, to the 1st", then "November". The exchange posts its own month figure some days later; December stood nowhere."""
    piece = ("const " + cut("market", "between=F.rows.filter(", ";\n") + ";const out=between;")
    rows = [[f"2026-{m}", 1, 2, 3 + i, None if m == "12" else 5] for i, m in enumerate(("10", "11", "12"))] + [["2027-01", 1, 2, 9, None]]
    stubs = "const tr=(h,s,q,ind)=>[h,q.foreign,ind.includes('Not here yet')],mName=m=>m;"
    assert said(piece, [dict(F=dict(rows=rows), L=dict(month="2026-11"), n=dict(month=n)) for n in ("2026-12", "2027-01")], stubs) == [[], [["2026-12", 5, True]]]
    table = cut("market", "put('moneyTable'", "]));")
    assert table.index("...between") < table.index("tr(lm,") and table.index("nowName,") < table.index("...between")


def _unfilled(code: str) -> list[str]:
    """The pieces "${name}" that stand inside plain quotes, where nobody fills them in."""
    found, stack, i, before = [], [], 0, "("
    while i < len(code):
        c = code[i]
        if stack and stack[-1] == "`":
            if c == "\\":
                i += 1
            elif c == "`":
                stack.pop()
                before = "x"
            elif code.startswith("${", i):
                stack.append("{")
                i += 1
                before = "("
        elif code.startswith("/*", i) or code.startswith("//", i):
            end = code.find("*/", i) + 1 if code[i + 1] == "*" else code.find("\n", i)
            i = end if end > i else len(code)
        elif c in "'\"" or c == "/" and before in "(,=:[!&|?{};>+":
            j, group = i + 1, False
            while code[j] != c or group:
                group = c == "/" and (code[j] == "[" or group and code[j] != "]")
                j += 2 if code[j] == "\\" else 1
            if c != "/" and "${" in code[i:j]:
                found.append(code[i:j + 1])
            i, before = j, "x"
        else:
            if c == "`" or c == "{":
                stack.append(c)
            elif c == "}":
                stack.pop()
            if not c.isspace():
                before = c
        i += 1
    assert not stack, "the scripts could not be read to their end"
    return found


def test_no_page_shows_the_name_of_a_figure_in_place_of_the_figure():
    """29 January 2027, Portfolio of the smaller companies: "Bought or kept at ${DAYEND}, so nothing has moved yet." """
    assert _unfilled("const a=`${b?'kept at ${DAY}':`${c}'s`}`,r=/['\"/]/g;") == ["'kept at ${DAY}'"]
    files = [*sorted(PAGES.glob("*/page.js")), PAGES.parent / "theme.js"]
    assert len(files) > 10
    assert {f.parent.name: _unfilled(f.read_text(encoding="utf-8")) for f in files if _unfilled(f.read_text(encoding="utf-8"))} == {}


def test_the_day_whose_index_close_is_missing_does_not_show_the_close_before_as_its_own():
    """Monday 4 January 2027 with the index files of Friday. Portfolio wrote "–" for the market in every table, and under its pictures "Mon 4 Jan 2027, live +6.6% Nifty Total Market"."""
    live = [["2027-01-01", 102, 106.6, 103], ["2027-01-04", 101.9, None, 102]]
    both = "const " + cut("portfolio", "carried=(L,o=", ";\n") + ";"
    first = both + cut("portfolio", "const g0=(L,k)", ",A=g0(") + ";const out=g0(live,'L').map(r=>r.slice(1,4).map(v=>v==null?null:+v.toFixed(1)));"
    assert said(first, [dict(live=live)]) == [[[2, 6.6, 3], [1.9, None, 2]]]
    second = both + cut("portfolio", "const fillup=L=>", ",A=fillup(") + ";const out=fillup(deep).map(r=>r.slice(1,4));"
    assert said(second, [dict(deep=[["2027-01-01", -5, -2.9, -6], ["2027-01-04", -5.8, None, -6.5]])]) == [[[-5, -2.9, -6], [-5.8, None, -6.5]]]
    tip = both + "const YO='',MK='',I2='',NA='\u2013',sg=v=>v.toFixed(1),day=d=>d," + cut("portfolio", "fillup=L=>", ",A=fillup(") + "," + cut("portfolio", "z=v=>v==null?", ",lw=") + \
        ",lw=d=>d[1],na=0,D=fillup(deep)," + cut("portfolio", "tip:i=>{const d=D[i],v=lw(d)", "'Momentum 50','thin']]}}").replace("tip:", "tip=") + "'Momentum 50','thin']]}};const out=tip(1).r.map(r=>r[1]);"
    assert said(tip, [dict(deep=[["2027-01-01", -5, -2.9, -6], ["2027-01-04", -5.8, None, -6.5]])]) == [["-5.8", "\u2013", "-6.5"]]
    assert "The market\u2019s last close here is of " in (PAGES / "portfolio" / "page.js").read_text(encoding="utf-8")
    assert "carried on with the indices to `:'of '}${longDay(ixTo)}" in (PAGES / "market" / "page.js").read_text(encoding="utf-8")


def test_after_a_crash_the_pages_still_measure_well():
    """26 February 2027, a made-up fall of 37% with three shares left. Portfolio: "Divi's is nearest: a fall of 18.0%"; Actions: ITC, 6.9%, to its averages.
    Dashboard: "on about 1 day in 1", and a picture with 38 lines one on the other."""
    near = "const PAST=[],UNDER='below its averages'," + cut("portfolio", "NEAR=F.held?", ";\n") + ";const out=[NEAR[0].s,NEAR[1].toFixed(1),NEAR[2]];"
    held = [dict(s="DIVISLAB", hi=-2.4, rule="high", room=18.0), dict(s="ITC", hi=-.2, rule="average", room=6.9)]
    assert said(near, [dict(F=dict(rules=dict(price=20), held=h)) for h in (held, held[:1])]) == [["ITC", "6.9", "below its averages"], ["DIVISLAB", "18.0", "to the 20% limit"]]
    often = "const " + cut("dashboard", "often=k=>", ",wide=") + ";const out=[1,2].map(often);"
    assert said(often, [{}]) == [["most days", "about 1 day in 2"]]
    steps = cut("dashboard", "const by=[1,2,5", "const L=") + "got.push(q)}const out=got;"
    many, usual = said(steps, [dict(lo=-37.1, hi=.4, got=[]), dict(lo=-2.2, hi=3.1, got=[])])
    assert many == [-35, -30, -25, -20, -15, -10, -5, 0] and usual == [-2, -1, 0, 1, 2, 3]
    one = "const nf=v=>String(Math.round(v)),t=0," + cut("market", "w0=v=>", "went=")[:-1] + ";const out=[0,1,1.4,2,38].map(v=>`${w0(v)} ${is1(v)}`);"
    assert said(one, [{}]) == [["0 are", "1 is", "1 is", "2 are", "38 are"]]


def test_portfolio_without_a_list_names_the_day_of_its_prices_and_has_no_steps_to_parts_that_are_not_there():
    """26 February 2027, no share left: "Prices to the close of" and nothing behind it, over four words that led nowhere."""
    piece = "const at={},gone=[];(()=>{" + cut("portfolio", "const ALONE=", "\nconst B=F.before") + "})();const out=[at['.asof']?.textContent??null,gone[0]];"
    stubs = "const $=k=>at[k]??={},$$=k=>(gone.push(k),[]),day=d=>d,header=()=>{},INCASH=()=>'';"
    have, without = said(piece.replace("const at={},gone=[];", "const at={},gone=[]," + stubs[6:]), [dict(F=dict(none=True, as_of="2027-02-26")), dict(F=dict(none=True))])
    assert have == ["Prices to the close of 2027-02-26", ".pick,#kinds,#ages,#tabs,#stops"] and without == [None, ".pick,#kinds,#ages,#tabs,#stops,.asof"]

    sold = "const out=`" + cut("guide", "${HO.length+D.left.length?", "${LIVE&&") + "`.trim();"
    assert said(sold, [dict(HO=h, D=dict(left=[]), SO=dict(up=u)) for h, u in (([], 0), ([1, 2, 3], 1))]) == ["It holds none now.", "Of the 3 it holds, 1 is up."]


def test_ranges_of_two_figures_before_the_point_fit_a_phone():
    """26 February 2027: "-40.1 to -34.3%" made Dashboard's table six pixels wider than a phone of 390, and the page scrolled sideways."""
    piece = "const out=`" + cut("dashboard", "${res.some(r=>", '"><caption') + "`;"
    row = lambda a, b, r, own=False: dict(res=[dict(a=a, b=b, r=r)], L=dict(ix=dict(own=own)))  # noqa: E731
    assert said(piece, [row(-35.8, -32.3, [-40.1, -34.3]), row(12.1, 3, [-2.2, 15.2]), row(1, 2, None), row(-10.2, 1, None, True)]) == [" two-digit", "", "", " two-digit"]
