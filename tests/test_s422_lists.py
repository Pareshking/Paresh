"""S422: what the words, the eye and the ear found on Screener, Watchlist, Data and Guide. One test for each mend that could come undone without a
sound: a figure, a condition, a control. Plain renamings have none."""
from __future__ import annotations

import re

import pytest

from tests.test_s388_second_reader import PAGES, cut, said


def page(name: str, kind: str = "js") -> str:
    return (PAGES / name / f"page.{kind}").read_text(encoding="utf-8")


# ── Screener ──────────────────────────────────────────────────────────────────

def names() -> str:
    """How the Screener writes sizes, a list with "and", and the groups of its filters."""
    return (cut("screener", "const SIZE1=", "\n") + "const orList=" + cut("screener", "a=>a.length<2?a.join('')", ",MONTHS=") + ";"
            + "const K={" + cut("screener", "  size:{g:'size'", "  place:{g:'place'") + "};")


def test_a_group_keeps_the_name_it_has_in_the_table():
    """ "gems, Jewellery And Watches and private Sector Bank": only the first letter of a name was made small."""
    got = said(names() + "const out=[K.industry.w(a),K.sector.w(s)];",
               [dict(a=["Gems, Jewellery And Watches", "Private Sector Bank"], s=["Healthcare", "Oil and gas"])])
    assert got == [["in Gems, Jewellery And Watches and Private Sector Bank", "in Healthcare and Oil and gas"]]
    assert not re.search(r"\blow\((top|k)\)|map\(low\)", page("screener"))               # nor in "Many shares, or one bet?"


def test_a_size_is_said_in_plain_words_and_asked_for_by_its_own_name():
    """The chip to press says both names, a chosen one the exchange's (S448: a plain word never stands alone), and so does the address."""
    filter_ = cut("screener", "o:()=>[L.sizes.map(s=>O('size',s,", ",n:()=>L.mixed")
    got = said(names() + f"const O=(k,v,l)=>[v,l],L={{sizes:['Next 50','Midcap 150','Microcap 250']}},G={{{filter_}}};const out=[G.o()[0],K.size.c(['Midcap 150','Nifty 50'])];", [{}])
    assert got == [[[["Next 50", "Next 50"], ["Midcap 150", "Middle-sized (Midcap 150)"], ["Microcap 250", "Micro (Microcap 250)"]], "Midcap 150, Nifty 50"]]


def test_what_is_left_under_the_bars_is_counted_in_words():
    """ "And 2 in 2 more." """
    got = said("const nk=String,pl=(n,a,b)=>n===1?a:b;" + cut("screener", "const andMore=", "\n") + "const out=andMore(n,k).replace(/<[^>]+>/g,'');", [dict(n=2, k=2), dict(n=1, k=1), dict(n=7, k=1)])
    assert got == ["And 2 shares in 2 more sectors.", "And 1 share in 1 more sector.", "And 7 shares in 1 more sector."]


def test_a_flag_is_read_out_with_a_day_and_one_month_is_one():
    """Who listens heard "listed 2026-08-17" and "1 months: 5 less"."""
    piece = "const toDay=s=>longDay(s)+' '+s.slice(0,4);" + cut("screener", "const flag=r=>", "\n") + "const out=/aria-label=\"([^\"]+)/.exec(flag(r))[1];"
    assert said(piece, [dict(r=dict(s="DHOOT", n="Dhoot Transmission", marks=["place from 2 of 5 periods", "listed 2026-08-17"]))]) == [
        "Dhoot Transmission: read one of its figures with care. place from 2 of 5 periods; listed 17\xa0August 2026"]
    assert not re.search(r"\$\{m\} months[: ]", page("screener"))


def test_the_file_is_named_by_its_list():
    name = cut("screener", "`screener_${", ";a.click()")
    got = said(f"const pl=(n,a,b)=>n===1?a:b,M={{asof:'2027-01-01'}};const out={name};", [dict(S=dict(list=k), FIT=[0] * n) for k, n in (("tm", 49), ("n1000", 1), ("small", 20))])
    assert got == ["screener_total-market_2027-01-01_49_shares.csv", "screener_nifty-1000_2027-01-01_1_share.csv", "screener_smaller-companies_2027-01-01_20_shares.csv"]


def test_what_the_others_count_as_other_income_is_left_out():
    """Where a filing was not read line by line our file adds one-offs and the part of companies held in part up as other income (profits.py), and
    the profit is without it: the line may not say that they are still in that profit."""
    line = cut("screener", "Line by line from the companies’ own filings", "`]]")
    assert "For the others, one-off gains and costs and the profit of part-owned companies count as other income and are left out with it" in line
    from src.newlook.lib import profits
    assert "Our file adds all five up as other income" in profits.__doc__ and "the part of companies held in part" in profits.__doc__


def test_the_shares_of_the_list_are_larger_on_the_map():
    """Orange and blue are 1.09 : 1 in the dark look: without the size nobody who sees no colours finds the 20."""
    got = said("const ours=r=>r.held;const " + cut("screener", "size=r=>ours(r)?", ",one=(r,i,c)") + ";const out=[size({held:1}),size({})];", [dict(rad=7)])
    assert got[0][0] >= 1.3 * got[0][1] == 1.3 * 7
    assert 'r="${size(r).toFixed(1)}"' in page("screener")


def test_right_opens_a_row_and_left_closes_it():
    press = cut("screener", "else if(e.key==='Enter'||e.key===' '||", "\n")[5:]
    got = said("let hit=0;const e={key,altKey:!!alt,preventDefault(){}},toggle=()=>{hit=1},r={dataset:{s:'A'},getAttribute:()=>String(open)};" + press + "const out=hit;",
               [dict(key=k, open=o, alt=a) for k, o, a in (("ArrowRight", False, 0), ("ArrowRight", True, 0), ("ArrowLeft", True, 0), ("ArrowLeft", False, 0), ("Enter", True, 0), ("Tab", False, 0),
                                                            ("ArrowLeft", True, 1), ("ArrowRight", False, 1))])
    assert got == [1, 0, 1, 0, 1, 0, 0, 0]                  # Alt with an arrow is the browser's own way back and forward
    assert "aria-label=\"${r.n}, ${ord(r.place)}${ours(r)?', in the portfolio':''}\"" in cut("screener", "function row(r,cs)", "\n")


def test_the_note_of_a_head_can_be_reached_and_is_told():
    """It went away as soon as the pointer moved onto it, and no screen reader ever said it."""
    js, css = page("screener"), page("screener", "css")
    assert "pointer-events" not in re.search(r"\.pop\{[^}]*\}", css)[0]
    assert "at.setAttribute('aria-describedby','pop')" in cut("screener", "function pop(at,html,k)", "\n") and "undescribe()" in cut("screener", "unpop=()=>", "\n")
    assert "POP.addEventListener('pointerenter',()=>clearTimeout(going))" in js and "$('#tb').addEventListener('pointerleave',()=>{clearTimeout(hov);goes()});" in js


def test_wider_letters_do_not_lay_the_headline_over_the_filters():
    """The box is of a fixed height only while the size of the letters is chosen."""
    css, head = page("screener", "css"), cut("screener", "function headline(){", "\n}\n")
    assert not re.search(r"\.scr h1\{[^}]*(?<!min-)block-size", css) and re.search(r"\.scr h1\.fit\{block-size:var\(--h\)", css)
    assert head.index("classList.add('fit')") < head.index("scrollHeight") < head.index("classList.remove('fit')")
    assert "flex-wrap:wrap" in re.search(r"\n\.fa\{[^}]*\}", css)[0] and not re.search(r"\.fb\{block-size", css)


def test_what_was_found_is_said_and_an_empty_list_is_no_list():
    got = said("const B={hidden:false,setAttribute(k,v){this.role=v},removeAttribute(){this.role=null}},SAY={},$=s=>s==='#say'?SAY:B,UNKNOWN='We do not know this name.';let SAYS=0;const clearTimeout=()=>0,setTimeout=f=>f();"
               + cut("screener", "const sayFound=", "\n") + "sayFound();const out=[B.role,SAY.textContent];", [dict(HITS=[1, 2], ASK=False), dict(HITS=[], ASK=False), dict(HITS=[1, 2], ASK=True)])
    assert got == [["listbox", "2 found"], [None, "We do not know this name."], ["listbox", "Which one do you mean? 2 found"]]


# ── Watchlist, Data and Guide ─────────────────────────────────────────────────

@pytest.mark.parametrize("name", ["watchlist", "data", "guide"])
def test_a_name_with_limited_at_its_end_is_found(name):
    """ "hdfc bank ltd." found nothing: the page keeps the names without it."""
    got = said(cut(name, "const noLtd=", "\n") + "const out=noLtd(t);", [dict(t=t) for t in ("hdfc bank ltd.", "HDFC Bank Limited", "hdfc bank lim", "Hero FinCorp Pvt Ltd", "Unlimited", "ITC", "ltd")])
    assert got == ["hdfc bank", "HDFC Bank", "hdfc bank", "Hero FinCorp", "Unlimited", "ITC", "ltd"]
    assert "const hunt=whole=>{const raw=noLtd(whole),q=plain(raw)," in page(name)


def test_a_change_among_the_reader_s_shares_is_one_sentence():
    """ "No. ... there was one such change among your shares: X: one offer, 25 August: under half a point"."""
    piece = cut("watchlist", "function splitWords(){", "\n") + "\nsplitWords();const out=T_.split.replace(/<[^>]*>/g,'').replace(/\\u00a0/g,' ');"
    got = said(piece, [dict(D=dict(acts=1, changed=c)) for c in ([["ABC", "2026-08-25", "rights", "", "ok", 1]], [["ABC", "2026-06-10", "split", "1 became 2", "ok", 0], ["ABC", "2026-08-25", "demerger", "", "ok", 1]])],
               "const T_={},put=(k,t)=>{T_[k]=t},has=()=>['ABC'],parts=c=>[c],ROWS={ABC:[1]},OTH={},sh=()=>({name:'Abc'}),list=['ABC'],full=s=>longDay(s)+' '+s.slice(0,4);")
    assert got == ["In twelve months there was one change among your shares: Abc offered new shares on 25 August 2026.",
                   "In twelve months there were two changes among your shares: Abc, 1 became 2 on 10 June 2026; Abc split off a part on 25 August 2026."]
    # Genus Power rose by 3.4% on the day it split off a part: how far the day moved its price is not what the page holds (S422)
    assert "half a per cent" not in page("watchlist")


@pytest.mark.parametrize("name,what", [("watchlist", "$('#say').textContent=$('[data-t=title]').innerText"), ("guide", "$('#say').textContent=b.innerText")])
def test_only_the_words_that_are_seen_are_read_out(name, what):
    """ "since Since 24 December", "217pass both filters": textContent reads the long and the short wording, and runs them together."""
    assert what in page(name) and "$('#say').textContent=b.textContent" not in page(name)


def test_one_day_at_one_price_is_one_day():
    """ "but for one days at one price"."""
    for name in ("watchlist", "data"):
        assert re.search(r"but for \$\{num\((\w+(?:\.\w+)?\[\d\])\)\} \$\{\1>1\?'days':'day'\} at one price", page(name)), name


def test_the_lowest_allowed_price_has_one_name():
    for name in ("screener", "watchlist", "data", "guide"):
        text = page(name) + page(name, "html")
        assert "lowest price allowed" not in text and "the lowest allowed," not in text and "daily limit" not in text, name


def test_the_buttons_of_data_may_take_a_second_line():
    """At 390 px "One at random" ran off the page. And the five figures of the sum end on one line, whatever their labels take."""
    css = page("data", "css")
    assert not re.search(r"#picks\{[^}]*nowrap", css) and re.search(r"\n\.acts\{[^}]*flex-wrap:wrap", css)
    assert "align-content:space-between" in re.search(r"\.steps li\{[^}]*\}", css)[0]


def test_what_the_failed_companies_add_is_said_of_the_past():
    """The gap had no name; the figure is the rate without the failed ones less the rate with the members of the time (data_checks.then_and_now)."""
    line = "const H1={lines:{rates}},Y=H1.lines.rates;let out='';const put=(k,t)=>{out=t};" + cut("data", "put('failedw',!H1.lines", "put('failedn'")
    got = said(line, [dict(rates=[10, 15, 12]), dict(rates=[10.2, 15, 11.1]), dict(rates=[10, 15, None])])
    head = "Counted with today’s members the past looks better than it was, mostly because they are in it for having grown."
    assert got == [head + " Leaving out the failed ones adds about 2 points a year.", head + " Leaving out the failed ones adds about 1 point a year.", head]


def test_the_owner_s_buttons_are_called_the_same_where_they_are_spoken_of():
    """ "This button and “Clear cached files” then rest": the name in the quotes is the name on the other button."""
    part = cut("data", "function tools(){", "/* ---- the rest, looked up")
    names = re.search(r"NAME=\{lists:'([^']+)',all:'([^']+)',clear:'([^']+)'\}", part).groups()
    assert set(re.findall(r"This button and “([^”]+)”", part)) == {names[0], names[2]}
    assert "Sync" not in part and "cached" not in part.lower()


def test_the_guide_stands_before_the_record_has_begun():
    """2024-06-04, and every day before 1 January 2026: KeyError, no page."""
    import pandas as pd
    from types import SimpleNamespace as NS

    from src.newlook.figures import guide
    y = NS(emptied=None, book=pd.DataFrame(columns=["Symbol", "Entry Date"]), series=None, assessed=pd.DataFrame(), ranking=pd.DataFrame({"Symbol": ["A"], "Market Cap (Cr)": [10.0], "Size": [None]}), record={}, ledger={})
    assert guide.holdings(y) == ([], []) and float(guide.weights(y).sum()) == 0
    sold = guide.sold(y)
    assert sold["live"] is None and sold["check"] is None and not sold["within_a_year"] and sold["up"] == 0
    assert "D.bought?`Bought or kept at the close of" in page("guide") and '(tm.record.get("live_meta") or {}).get("fill_date")' in open(guide.__file__, encoding="utf-8").read()


def _drawn(what: str, wide: int, phone: bool, **given) -> tuple[list, int]:
    """The words of a picture of the Guide with where they stand, and its height: [text, x, y, anchor]."""
    frame_ = ("const words=[],T=(x,y,t,c,a='start')=>{words.push([String(t),Math.round(x),Math.round(y),a]);return''},H=()=>'',disc=()=>'',box=()=>'',INK='',I2='',MK='',DAYT='',phone={matches:" + str(phone).lower() +
              "},hh=(a,b)=>phone.matches?a:b,rs2=v=>'R'+v,inr=v=>String(v).replace(/(\\d)(?=\\d{3}$)/,'$1,'),crore=v=>v+' Cr',X=(a,b,p,q)=>v=>p+(v-a)/(b-a)*(q-p);let out;const frame=(f,o)=>{const d=o.draw(" + str(wide) + "," + ("16" if phone else "0") + ");out=[words,d.h]};")
    return said(frame_ + cut("guide", f"function {what}(f){{", "\nfunction " if what != "cSize" else "\n/* ---- the words") + f"\n{what}();", [given])[0]


def test_every_bar_of_the_guide_s_cheap_share_has_its_figure_on_the_phone():
    """Three pairs, each with its own scale, and no figure at any of them at 390 px."""
    low = dict(V=dict(p0=38, p1=10, s0=874, s1=10834), D=dict(to="2027-01-01"))
    for phone, wide in ((True, 390), (False, 658)):
        words, _ = _drawn("cLow", wide, phone, **low)
        assert [w[0] for w in words] == ["One share", "R38", "R10", "Number of shares", "874 crore", "10,834 crore", "The whole company", "33212 Cr", "108340 Cr"]
    words, high = _drawn("cLow", 390, True, **low)
    assert all(w[1] == 16 for w in words) and all(b[2] - a[2] >= 16 for a, b in zip(words, words[1:])) and words[-1][2] < high


@pytest.mark.parametrize("wide", [320, 390, 658, 676, 900])
def test_what_the_middle_company_is_worth_stands_under_every_circle(wide):
    groups = [["Nifty 50", 297000], ["Next 50", 136000], ["Midcap 150", 57800], ["Smallcap 250", 17000], ["Microcap 250", 6700], ["our smaller list", 1900]]
    words, high = _drawn("cSize", wide, wide < 600, SZ=groups)
    assert [w[0] for w in words[::2]] == ["Nifty 50", "Next 50", "Midcap 150", "Smallcap 250", "Microcap 250", "Smaller"] and [w[0] for w in words[1::2]] == [f"{v} Cr" for _, v in groups]
    assert max(w[2] for w in words) < high
    wide_ = lambda t: len(t) * (5 if wide < 420 else 6.6)  # noqa: E731
    left = lambda w: w[1] - {"middle": .5, "end": 1}[w[3]] * wide_(w[0])  # noqa: E731
    lines = {}
    for w in words:
        lines.setdefault(w[2], []).append((left(w), left(w) + wide_(w[0]), w[0]))
    for of in lines.values():
        assert all(a[1] < b[0] for a, b in zip(sorted(of), sorted(of)[1:])), of


@pytest.mark.parametrize("name", ["screener", "watchlist", "data", "guide"])
def test_a_button_is_called_what_it_says(name):
    """Who steers by voice says what he sees: a name of its own must hold the words that stand on the button or the link."""
    whole = page(name) + page(name, "html")
    text, was = whole, ""
    while was != text:
        was, text = text, re.sub(r"\$\{[^{}]*\}", "", text)                           # what is filled in, from the inside out
    for tag, label, words in re.findall(r"<(button|a)\b[^>]*aria-label=\"([^\"]+)\"[^>]*>([^<]*[A-Za-z]{3}[^<]*)</\1>", text + whole):
        if "${" in label + words:
            continue
        assert words.strip().lower() in label.lower(), (tag, label, words)
