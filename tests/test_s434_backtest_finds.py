"""What was found on Backtest on 2 January 2027 by pressing everything on it: each mend with the case it was found in. The page's whole script is run in node
with a page that answers to everything and holds nothing, so its pictures, readings and sentences are the ones a reader gets."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

from src.newlook.figures import backtest
from tests.test_s388_backtest_page import NODE, PAGE, SCRIPT, THEME, WHOLE, sentences

CSS = (PAGE / "page.css").read_text(encoding="utf-8")
# an element that takes every call and keeps what is written into it; $ gives the same one for the same words
DOM = """
const any=id=>{const f=function(){return any()};if(id)f.id=id;return new Proxy(f,{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k===Symbol.iterator?function*(){}:k==='then'?undefined:k in t&&!['name','length'].includes(k)?t[k]:k==='length'?0:k==='value'?'1':k==='matches'?false:['textContent','innerHTML'].includes(k)?'':any(),
  set:(t,k,v)=>{t[k]=v;return true},has:()=>true})};
const BOX1={},LISTS={},DREW={},$=(s,h)=>BOX1[(h?h.id+' ':'')+s]??=any((h?h.id+' ':'')+s),$$=s=>LISTS[s]||[],frame=(h,o)=>{DREW[h.id]=o},thing=o=>Object.assign(any(),o);
const document={documentElement:any(),body:any(),fonts:{ready:new Promise(()=>{})},createElement:any,createElementNS:any,addEventListener(){},querySelector:any,getElementById:()=>null},
  matchMedia=()=>({matches:false,addEventListener(){}}),localStorage={getItem:()=>null,setItem(){}},sessionStorage=localStorage,location={hash:'',search:'',pathname:'/',href:'http://x/'},history={state:null,replaceState(){},pushState(){}},
  addEventListener=()=>{},innerWidth=1440,innerHeight=900,requestAnimationFrame=()=>{},scrollBy=()=>{},ResizeObserver=class{observe(){}disconnect(){}},Option=class{},getComputedStyle=()=>({paddingLeft:'48'}),scrollY=0,
  NS='',QUEUE={add(){},do(h,f){f()},wait(){},now(){},later(){},to(){}},folds=()=>()=>{},change=f=>f(),header=()=>{},holds=()=>{},slimBar=()=>{},tabs=()=>{},sideways=()=>{};
const text=svg=>[...svg.matchAll(/<text[^>]*>(.*?)<\\/text>/g)].map(m=>m[1].replace(/<[^>]+>/g,''));
"""
WORDS = re.sub(r"^const \$=.*$", "", THEME[:THEME.index("/* ---------- chart frame")], flags=re.M).replace("const put=(n,h)=>", "const SAID={},put=(n,h)=>{SAID[n]=h;put0(n,h)},put0=(n,h)=>", 1)
SHAPES = THEME[THEME.index("const pathOf="):THEME.index("/* ---------- header ----------")]


def page(ask: str, do: str = "", whole: dict | None = None):
    """What the page's own script says to `ask`, after `do`; both stand at the end of it."""
    if NODE is None:
        pytest.skip("node is not here")
    whole = backtest.in_points(whole or WHOLE)
    figures = {"DATA": backtest.make(whole)["DATA"], "OWN": whole["own"], "BUYS": whole["buys"], "LISTS": whole["lists"], "NAMES": whole["names"]}
    js = "\n".join((DOM, WORDS, SHAPES, f"const FIGURES={json.dumps(figures)};", "{", SCRIPT.rstrip().removesuffix("}"), do, f"console.log(JSON.stringify({ask}))", "}}"))
    done = subprocess.run([NODE, "-"], input=js, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-1500:]
    return json.loads(done.stdout.strip().splitlines()[-1])


# ── a colour in the reading line is a colour of the picture ───────────────────

LOOK = """
/* the colours a picture draws, and every colour its readings name that it does not draw */
const INKS={'var(--yours)':/class="orange|var\\(--yours\\)|url\\(#st/,'var(--mkt)':/class="blue|var\\(--mkt\\)/,'var(--ink)':/class="oink|(fill|stroke):var\\(--ink\\)/,'var(--ink2)':/var\\(--ink2\\)/};
const wrong=(id,o)=>{const svg=o.draw(700,0).svg,bad=new Set();for(const t of[...(o.rest?[o.rest]:[]),...Array.from({length:o.n},(_,i)=>o.tip(i))])t.r.forEach(([c,v,w,k=''])=>{if(c&&!(INKS[c]||/$^/).test(svg)||/dash thin/.test(k)&&!/class="orange old/.test(svg))bad.add(id+': '+w.replace(/\\d+/g,'N'))});return[...bad]};
const all=()=>Object.entries(DREW).filter(([,o])=>o.n).flatMap(([id,o])=>wrong(id,o));
const clear1=()=>Object.keys(DREW).forEach(k=>delete DREW[k]);"""


def test_a_mark_stands_only_beside_what_the_picture_draws():
    """Six pictures had one that nothing in them answers to: the years (the other rules, dashed), the orders (the index), the lead by start year (in ink, drawn in grey), the cash of the
    older rules, and in the reader's own Result the years and the months (today's rule)."""
    n, jan, old = page("[N1,A1,(OLD=true,G=RO,whose(),all())]", LOOK + "const N1=Object.values(DREW).filter(o=>o.n).length,A1=all();")
    assert n >= 15 and jan == [] and old == []


def test_a_mark_in_the_result_as_well():
    from tests.test_s434_measures import BETTER
    from tests.test_s434_page import answer

    got = json.dumps(answer(BETTER))
    ids, bad = page("[Object.keys(DREW),all()]", LOOK + f"const Q1=solve({{set:null,ch:{{ever:'20'}}}},{got}),E1=more(Q1,1);clear1();Object.entries(E1[1]).forEach(([k,f])=>f($('#o-p-'+k)));")
    assert {"#o-p-grow", "#o-p-falls", "#o-p-years", "#o-p-lead", "#o-p-months", "#o-p-spans"} <= set(ids) and bad == []


# ── figures of one set of rules under the other ───────────────────────────────

def test_the_lead_that_is_halved_is_the_one_of_the_rules_chosen():
    """“8.7 points a year since 2022” stood under the rules until December 2026 as well: theirs are 3.6, and 2.4 behind since July 2024."""
    def lead(k, first):
        m = [r for r in WHOLE["months"] if r[0] >= first]
        a = []
        for j in (k, 3):
            v = 1.0
            for r in m:
                v *= 1 + r[j] / 100
            a.append(100 * (v ** (12 / len(m)) - 1))
        return a[0] - a[1]
    jan, old = (sentences(WHOLE, old=o)["why-half"] for o in (False, True))
    for first, name in (("2022-01", "2022"), ("2024-07", "2024-07")):
        assert abs(lead(1, first) - WHOLE["J"]["since"][name]) < .05                      # the page's own count, for the rules it holds one of
    say = lambda v, only="only ": f"{abs(v):.1f} points a year behind" if v < 0 else f"{only}{v:.1f} points a year"
    assert jan == f"{lead(1, '2022-01'):.1f} points a year since 2022 and {say(lead(1, '2024-07'))} since July 2024"
    assert old == f"{lead(2, '2022-01'):.1f} points a year since 2022 and {say(lead(2, '2024-07'))} since July 2024, with the rules until December 2026"


def test_the_shares_with_another_sector_are_named_as_januarys():
    assert "shares it held that" in sentences(WHOLE)["sec-other"] and "shares the rules from January 2027 held that" in sentences(WHOLE, old=True)["sec-other"]


def test_the_depth_beside_a_choice_goes_with_its_words():
    """With thirty shares, or another list, the chosen lines showed today's rule's own 66%: “135th place, four and a half times 30 shares: 66%”."""
    ask = "Object.fromEntries(['shares:auto','place:auto','maxshare:auto','grow:15','keepavg:200'].map(k=>[k,[$('.of',$(`[data-o=\"${k}\"]`,SH)).textContent,$('small',$(`[data-o=\"${k}\"]`,SH)).innerHTML]]))"
    of = lambda ch: page(ask, f"ownFall({{set:null,ch:{json.dumps(ch)}}});")
    own = WHOLE["own"]
    today, tried = f"{round(abs(own['fall5']))}%", f"{round(abs(own['tries']['stocks: 30'][2]))}%"
    assert today != tried and {v[0] for v in of({}).values()} == {today}
    got = of({"shares": "30"})
    assert got["place:auto"][0] == tried and got["maxshare:auto"] == ["", "Follows the number of shares"] and got["grow:15"][0] == today and got["keepavg:200"][0] == today
    got = of({"list": "mid150"})
    assert [got[k][0] for k in ("shares:auto", "place:auto", "maxshare:auto", "grow:15")] == [""] * 4 and got["grow:15"][1] == "Follows the number of shares"
    got = of({"buyavg": "off"})
    assert got["keepavg:200"] == ["", "Follows what is asked for buying"] and got["place:auto"][0] == today
    assert page("[1]", "const e1=thing({});LISTS['[data-hd]']=[e1];ownFall({set:null,ch:{list:'mid150'}});if(e1.textContent!=='What our test found, on the Nifty 500')throw Error(e1.textContent)")


# ── the reader's own test ─────────────────────────────────────────────────────

def test_the_growth_of_a_short_run_has_lines_to_read():
    """One line across and “each line across is ten times as much as the one below it”; the picture must name the sums it draws."""
    ask = "[[{from:'270'},DREW['#a']],[{},DREW['#b']]].map(([d,o])=>[o.how,text(o.draw(358).svg).filter(t=>/₹/.test(t)),o.tip(3).r.length])"
    short, long = page(ask, "for(const[k,ch]of[['#a',{from:'270'}],['#b',{}]]){const R=solve({set:null,ch});grow($(k),R,null)}")
    assert "ten times" not in short[0] and "equal percentages" in short[0] and len(short[1]) >= 3 and "₹1 lakh" in short[1]
    assert "ten times" in long[0] and long[1] == ["₹1 lakh", "₹10 lakh", "₹1 Cr"]


def test_months_alone_are_saved_and_drawn_once():
    """Only the months changed: “Save it” did nothing, for no field was there, and the picture drew one line over the other under two names."""
    from tests.test_s434_measures import LIVE
    from tests.test_s434_page import answer

    got = answer(LIVE)
    for k in ("yours", "live"):
        got[k].pop("st")
    html, tips = page("[$('#o-body').innerHTML,DREW['#o-line'].tip(5).r.map(r=>r[2])]", f"{{const d={{set:null,ch:{{from:'270'}}}};ST.done={{d,R:solve(d,{json.dumps(got)}),nth:1,old:''}};ownResult()}}")
    assert 'id="o-save"' in html and tips == ["today’s rule", "Nifty 500"]
    assert 'id="o-save"' not in page("$('#o-body').innerHTML", "ST.done=null;save=()=>{};ownResult();")


def test_tax_costs_and_idle_settings_are_no_tries():
    """“Change number 14 you have tried” and “nobody can say how much of the gap is luck” for another tax rate; a setting that does nothing counted as well."""
    mixes = [{"taxs": "30"}, {"taxl": "10", "exempt": "2"}, {"cost": "0.5", "taxs": "30"}, {"charges": "b0.1"}, {"thin": "on"}, {"rsidays": "20"}, {"buybacks": "1"}, {"stop": "15", "buybacks": "1"}, {"day": "3"}, {"ever": "20"}]
    got = page(f"{json.dumps(mixes)}.map(ch=>{{const R=solve({{set:null,ch}});return[R.kind,counts(R),R.key]}})")
    assert [g[0] for g in got] == ["tax", "tax", "cost", "cost", "cost", "live", "live", "none", "day", "none"]
    assert [g[1] for g in got] == [False] * 7 + [True] * 3 and got[7][2] == "buybacks=1;stop=15"
    words = page("[headline(R1),luck(R1,14)]", "const R1=Object.assign(solve({set:null,ch:{taxs:'30'}}),{you:{y:27.2,t:21.6},live:{y:27.2,t:23.1}});")
    assert words[0] == ["Only the tax is another one.", "The same shares on the same days: 21.6% a year after tax instead of 23.1%."] and "only the tax is another" in words[1] and "14" not in words[1]


def test_a_ready_set_has_its_average_of_five_buying_days():
    """The page itself prints it: 23.6% for the rules until December 2026; the Result had no such row."""
    want = next(s for s in WHOLE["sets"] if "y5" in s)["y5"]
    row = page("rowsOf(R1,[R1.you]).find(r=>/five buying days/.test(r[0]))", "const R1=solve({set:'december',ch:{}});")
    assert row[1] == [f"{want:.1f}%"] and row[2] == f"{WHOLE['own']['base5']:.1f}%"


def test_an_emptied_field_holds_no_number():
    """The old number stayed in force, in the head, the chip and Apply, while its field was empty."""
    ask = "[ST.d.ch.shares,bads(ST.d).map(b=>b[1]),shown(SB.shares),chipsOf(ST.d)]"
    empty = "LISTS['[data-own^=\"shares:0:\"]']=[{value:''}];own1(SB.shares,0);"
    got = page(ask, "ST.d={set:null,ch:{shares:'12'}};" + empty)
    assert got[0] == "x" and got[1] == ["“How many shares” needs a whole number from 1 to 200."] and got[2] == "no number yet" and got[3] == [["shares", "How many shares: no number yet"]]
    assert page(ask, "ST.d={set:null,ch:{shares:'30'}};" + empty)[0] == "30"                # the field is chosen, nothing was typed yet: the choice stands
    assert page("unpack('1~shares_x').d.ch") == {}


def test_two_side_by_side_carry_no_mark_of_a_line():
    html = page("[table(R1,[R1.live,R1.live],['A','B'],undefined,false),table(R1,[R1.live])]", "const R1=solve({set:null,ch:{}});")
    assert "inkk" not in html[0] and html[0].count('class="nm3"') == 2 and "inkk" in html[1] and "-webkit-line-clamp:3" in CSS


def test_a_month_of_ones_own_waits_for_the_month():
    assert "else if(s.month)i.closest('.oo').querySelector('select').focus(" in SCRIPT


def test_copied_is_said_where_it_was_pressed():
    assert "b.textContent='Copied'" in SCRIPT[SCRIPT.index("else if(a==='copy1'"):SCRIPT.index("else if(a==='name'")]


# ── the switches and the buttons of the page ──────────────────────────────────

def test_a_switch_keeps_the_tables_and_the_focus():
    """The switch of the tax dropped the focus (it was given before the new one was drawn), and every switch shut the open tables of figures."""
    got = page("K1", """const K1=[];LISTS['main .figs[aria-expanded="true"]']=['c-fall','c-tax'].map(id=>({closest:()=>({id})}));
      for(const[id,on,hidden]of[['c-fall','false',false],['c-tax','true',false]])BOX1['#'+id+' .figs']={hidden,getAttribute:()=>on,click:()=>K1.push(id)};tabled(()=>K1.push('drawn'));""")
    assert got == ["drawn", "c-fall"]
    tax = SCRIPT[SCRIPT.index("sw.addEventListener('change'"):SCRIPT.index("$('#totax')")]
    assert tax.index("marked()") < tax.index(".focus(") < tax.index("},AFTER?")                 # inside what change() draws


def test_the_unseen_line_of_a_marked_day_follows_the_tax():
    """The button moved 23 px under the finger: the line kept its room for the words before tax."""
    assert ", before tax" in page("$('#holdsay').innerHTML", "AFTER=true;marked();") and ", before tax" not in page("$('#holdsay').innerHTML", "AFTER=false;marked();")


def test_the_fall_of_the_older_rules_has_no_empty_strip():
    jan, old = page("[F1,(OLD=true,G=RO,theFall(),f1a())]", "const f1a=()=>{const o=DREW['#c-fall'];return[700,358].map(w=>{const g=o.draw(w,0);return[g.h,/In cash/.test(g.svg)]}).concat([o.tip(5).r.length,o.tip(5).r[2][1]])},F1=f1a();")
    assert [x[0] for x in jan[:2]] == [x[0] for x in old[:2]]                                 # the page below does not move
    assert [x[1] for x in jan[:2]] == [True, True] and [x[1] for x in old[:2]] == [False, False] and old[3] == "" and jan[3].endswith("%")


def test_no_figure_of_the_cash_lies_on_a_taller_column():
    """“51” stood half on the black column of 70 beside it."""
    svg = page("DREW['#c-cash'].draw(390,16).svg")
    bars = [tuple(map(float, m)) for m in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" style="fill:var\(--ink\)"', svg)]
    for x, y, a, t in re.findall(r'<text x="([\d.]+)" y="([\d.]+)" class="n" text-anchor="(\w+)"[^>]*>(\d\d)</text>', svg):
        x, y = float(x), float(y)
        left = {"start": x, "middle": x - 8.5, "end": x - 17}[a]
        assert not [b for b in bars if b[0] < left + 16 and b[0] + b[2] > left + 1 and b[1] < y - 4], (t, a)


def test_back_leads_to_the_button_far_below():
    """Three buttons near the foot of the page change the rule 18,300 px above them; Back put the rule back and left the reader there."""
    got = page("[A1,$('#answer').innerHTML]", "openLine=()=>{};const el1=thing({getBoundingClientRect:()=>({top:410})});take('months: 3',el1);const A1=$('#answer').innerHTML;take('months: 3');")
    assert "Back to where you were" in got[0] and "Back to the rule" in got[1]
    back = SCRIPT[SCRIPT.index("$('#slot').addEventListener('click'"):]
    assert "scrollBy({top:w.el.getBoundingClientRect().top-w.y" in back[:900] and SCRIPT.count("take(b.dataset.ch,b)") == 1


def test_the_box_of_choices_opens_in_sight():
    assert "b.scrollIntoView({block:'nearest'" in SCRIPT[SCRIPT.index("function choose(k)"):SCRIPT.index("function shut(back)")]


def test_after_tax_the_picture_says_what_a_day_shows():
    """In March 2000 the rule stands at the same figure before and after tax, the index does not: its tax is taken as if sold that day."""
    say = lambda after: page("DREW['#c-line'].how", f"AFTER={after};theLine();")
    assert "the index counts as if sold that day" in say("true") and "as if sold that day" not in say("false")
    i = WHOLE["w"].index(next(d for d in WHOLE["w"] if d >= "2000-03-01"))
    assert WHOLE["tax"][0][i] == pytest.approx(WHOLE["line"][0][i], rel=1e-3) and WHOLE["tax"][2][i] < WHOLE["line"][2][i] * .96


# ── the owner's remarks of 2 January 2027 on this page ────────────────────────

HTML = (PAGE / "page.html").read_text(encoding="utf-8")
ALL = "Object.entries(DREW).filter(([,o])=>o.n).flatMap(([k,o])=>[...(o.rest?[o.rest]:[]),...Array.from({length:o.n},(_,i)=>o.tip(i))].map(t=>[k,t.h,t.r]))"


def test_the_selling_rule_is_below_its_200_day_average():
    """The owner, 10:55: every page says it so; the other average is told once in the Guide. Only the setting in the own test keeps its name."""
    others = SCRIPT[:SCRIPT.index("{id:'keepavg'")] + SCRIPT[SCRIPT.index("{id:'review',g:'now'"):SCRIPT.index("const LIVEWORDS=")]
    assert not re.search(r"both averages|averages, of", others + HTML, re.I) and "'200','Both averages, of 200 and 50 days'" in SCRIPT
    assert "<li>below its 200-day average</li>" in page("$('#sells').innerHTML") and f"below the 200-day average {WHOLE['J']['by']['200-day average']}" in sentences(WHOLE)["groups-s"]
    changed = page("D.chg.map(c=>[c[0],swap(c[0]).sa??null]).filter(r=>r[1])")
    assert dict(changed) == {"buy: no average needed": "no longer sold below an average", "sell: no average": "no longer sold below an average", "place only (no average, no high)": "no longer sold below an average",
                             "sell 200-day off + trail 25%": "no longer sold below an average", **{f"sell: below {n}-day": f"below its {n}-day average" for n in (50, 100, 150, 250)}}


@pytest.mark.parametrize("old", [False, True])
def test_every_reading_says_what_it_counts(old):
    """“+4.8 points · rule against index”, “46 months · in the Nifty 500”, “50 · none left”, “18 of 27 · times it did better”: who did, of what, over which time."""
    told = page(ALL, "OLD=true;G=RO;whose();" if old else "")
    words = {}
    for k, h, r in told:
        words.setdefault(k, set())
        for _, value, what, *_ in r:
            assert what or not re.match(r"[+\u2212₹]?\d", value), (k, h, value)                 # no figure without words
            words[k].add(what)
        words[k].add(re.sub(r"\d.*", "", h))
    assert "the rule against the index" in words["#c-near"] and "the index below its record, when the month began" in words["#c-near"]
    assert "the rule below its start" in words["#c-start"] and "times the rule did better" in words["#c-cal"] and "below its best lead" in words["#c-lead"]
    assert any(w.startswith("Below the last high") for w in words["#c-fall"]) and "to the rule’s result" in words["#c-buys"]
    assert all("% a year" in v for k, h, r in told if k == "#c-luck" for _, v, w, *_ in r if w in ("usually", "the luckiest"))
    expect = [(h, r) for k, h, r in told if k == "#c-expect" and r]
    assert expect[0][0] == "Held for 1 year: ahead of the Nifty 500 after tax" and expect[0][1][1][2] == ("in 100: the rules from January 2027 ahead of these" if old else "if none of the lead stays")


def test_what_is_the_same_in_every_row_stands_once():
    for k, rows, once in (("#c-yard", "% a year", 1), ("#c-halves", "from July 1999", 1), ("#c-blocks", "June to June", 0)):
        svg, how = page(f"[text(DREW['{k}'].draw(358,16).svg).concat(text(DREW['{k}'].draw(800,0).svg)),DREW['{k}'].how]")
        assert not [t for t in svg if rows in t] and how.count(rows) == once, k
    assert re.search(r"#t-meas.*", SCRIPT)[0].count("no interest taken off") == 1 and "blocks of five years, June to June" in page("$('#blocks-h').textContent")


def test_what_is_named_first_says_why():
    """The start picker stood at February 2000 and a day button at October 2008, whatever the figures; now they are the worst start and the month with most cash."""
    assert page("[$('#sy').value,$('#sm').value]") == [int(x) for x in WHOLE["R"]["jan"]["st"]["lw"][0].split("-")]
    other = json.loads(json.dumps(WHOLE))
    other["R"]["jan"]["st"]["lw"][0] = "2003-05"
    for r in other["lists"]:
        r[1] = 95.0 if r[0].startswith("2005-03") else r[1]
    sy, row = page("[[$('#sy').value,$('#sm').value],$('#holdrow').innerHTML]", whole=other)
    assert sy == [2003, 5] and ">March\u00a02005<" in row and "when it held most cash" in row
    assert "No start was worse." in page("$('#istart').innerHTML") and page("DREW['#c-start'].rest.h").startswith("The worst start")


def test_no_sentence_hangs_on_the_day_it_was_written():
    """Right on the day they were written and wrong a month later: “January’s rules”, “the rule until December”, “over these 27 years”, a fixed 72 of 100."""
    shown = re.sub(r"/\*.*?\*/", "", SCRIPT, flags=re.S) + HTML
    assert not re.search(r"January’s (rule|only|ahead)|until December[,. ](?!2026)|[Oo]ver (these )?27 years|72 of 100|this year|so far this|not here yet|January’s list", shown)
    later = json.loads(json.dumps(WHOLE))
    later["expect"]["jan"][0], later["expect"]["made"], later["expect"]["loses_in_ten"] = [50, 52], "2027-12-31", 4
    assert page("[SAID['ex-h'],SAID['ex-day'],/4 in 10 lose money/.test($('#exl').outerHTML)]", whole=later) == ["five", "31\u00a0December\u00a02027", True]


def test_the_name_of_another_place_can_be_pressed():
    from tests.test_s388_second_reader import PAGES
    shown = re.sub(r"/\*.*?\*/", "", SCRIPT, flags=re.S) + HTML
    bare = re.sub(r"<(a|button)\b[^>]*>.*?</\1>", "", shown, flags=re.S)
    assert not re.search(r"“(Your own test|My tests|Result)”|[Tt]he (Guide|Dashboard)\b|\b(on|see) Portfolio", bare)
    for name, part in set(re.findall(r'href="(portfolio|guide)#([\w-]+)"', shown)):
        text = "".join((PAGES / name / f).read_text(encoding="utf-8") for f in ("page.html", "page.js"))
        assert re.search(rf'id="{part}"|ask\(\'{part}\'|id:\'{part}\'', text), (name, part)
    assert 'id="p-rec"' in (PAGES / "dashboard" / "page.html").read_text(encoding="utf-8") and 'href="./#p-rec"' in HTML
    notes = page("notes({set:null,ch:{list:'mid150',rsidays:'20'}},null)")
    assert any('data-goto="shares"' in n for n in notes) and any('data-goto="rsidays"' in n for n in notes)


def test_a_word_that_opens_a_setting_wears_the_shared_look_and_no_line_in_the_colour_of_the_rule():
    here = Path(backtest.__file__).parents[3] / "static" / "newlook" / "pages" / "backtest"
    js, css = ((here / n).read_text(encoding="utf-8") for n in ("page.js", "page.css"))
    assert '<button type="button" class="w press${Z[k]' in js
    assert not [r for r in css.splitlines() if r.startswith((".w{", ".w:", ".w[")) and "--yours" in r]
