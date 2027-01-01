"""S415, part 2: the code of the new pages read by someone who did not write it (2 January 2027)."""
from __future__ import annotations

from tests.test_s388_second_reader import PAGES, cut, said


def test_only_a_symbol_of_the_exchange_is_taken_from_a_holdings_file():
    """A broker's file also has lines such as a total or a note: they were kept as shares, and written into the page as they stood."""
    sym = cut("actions", "const SYM=", "/* what can be a symbol")
    take = cut("actions", "function csv(text){", "\n\n/* ---------- 6.")
    files = ["Instrument,Qty.,Avg. cost\nTITAN-EQ,5,3500\nM&M,2,\nBAJAJ-AUTO,1,9000\nTotal (3 shares),8,\n<b>note</b>,1,1\n", "a,b\n1,2\n"]
    got = said("const all=csv(FILE),out=all&&[all.filter(m=>SYM.test(m.s)).map(m=>[m.s,m.q,m.price]),all.filter(m=>!SYM.test(m.s)).map(m=>m.s)];out",
               [{"FILE": f} for f in files], before=f"const F={{was:{{}}}},known=()=>false;{sym}{take};")
    assert got == [[[["TITAN", 5, 3500], ["M&M", 2, None], ["BAJAJ-AUTO", 1, 9000]], ["TOTAL (3 SHARES)", "<B>NOTE</B>"]], None]
    page = cut("actions", "function load(){", "function own(){") + cut("actions", "if(e.target.id!=='csv'", "'The file could not be read'")
    assert page.count("SYM.test(m.s)") == 3 and "this line was left out" in page       # what the browser kept, the file, and the words for what was left out


def test_an_address_of_the_site_before_or_in_capitals_opens_the_list_it_names():
    """A kept link with ?sys=nano, as today's pages write it, opened the Total Market's plan and record without a word."""
    theme = (PAGES.parent / "theme.js").read_text(encoding="utf-8")
    asked = theme[theme.index("const listWord="):theme.index("/* the list a reader chose goes with him")]
    got = said("out", [{"Q": q} for q in ("?sys=nano", "?sys=1000", "?sys=750", "?list=SMALL", "?list=nosuch", "?list=small&sys=1000", "")],
               before=f"const location={{search:Q}};{asked};const out=listAsked();")
    assert got == ["small", "n1000", "tm", "small", None, "small", None]


def test_no_page_reads_the_part_of_an_address_unguarded():
    """A % that is no code after the # stopped eight pages: "could not be drawn just now"."""
    for page in PAGES.glob("*/page.js"):
        assert "decodeURIComponent(location.hash" not in page.read_text(encoding="utf-8"), page.parent.name
    assert "catch {return ''}})(), part" in (PAGES.parent / "frame.js").read_text(encoding="utf-8")


def test_a_choice_the_screener_does_not_have_is_told():
    page = (PAGES / "screener" / "page.js").read_text(encoding="utf-8")
    assert "||void st.lost.push(x.trim())" in page and "This link asks for ${and(" in page and "if(LOST.length){LOST=[];notices()}" in page


def test_an_industry_with_a_comma_in_its_name_stays_one_choice():
    """Two industries, one of them "Gems, Jewellery And Watches": the page's own address was split inside that name and the filter was lost."""
    known = ["gems, jewellery and watches", "private sector bank", "gems"]
    asked = ["Private Sector Bank,Gems, Jewellery And Watches", "gems, jewellery and watches", "Gems,Private Sector Bank", "Foo, Private Sector Bank", "20", ",,"]
    page = (PAGES / "screener" / "page.js").read_text(encoding="utf-8")
    got = said("const out=namesIn(ASKED,KNOWN)", [{"ASKED": a, "KNOWN": known} for a in asked], before=cut("screener", "function namesIn", "function read(q){"))
    assert got == [["Private Sector Bank", "Gems, Jewellery And Watches"], ["gems, jewellery and watches"], ["Gems", "Private Sector Bank"], ["Foo", "Private Sector Bank"], ["20"], ["", ""]]
    # the notice stands until the reader chooses: the address is kept while it does, and nothing is called missing before the list asked for has come
    assert "LATER||LOST.length?location.href" in page and "LOST=LATER?[]:st.lost" in page


def test_a_line_of_names_under_lines_with_figures_loses_none():
    """"TCS 10 / INFY 5 / ITC, SBIN, RELIANCE" gave three shares and an empty box; a row of a statement is still one share."""
    page = (PAGES / "watchlist" / "page.js").read_text(encoding="utf-8")
    at = page.index("const W=J.map((x,i)=>({...x,i,r:what(x.t)}))")
    row = page[at:page.index("});\n  if(!add.length", at)]
    know = "const KNOWN={ITC:'ITC',SBIN:'SBIN',RELIANCE:'RELIANCE','Reliance Industries':'RELIANCE'},what=t=>KNOWN[t]?{c:KNOWN[t]}:null,isFig=w=>/^[\\d.,]+$/.test(w),isIsin=()=>false,plain=t=>t;"
    piece = "const out=[],take=t=>out.push(t);(()=>{const J=cells.filter(c=>!isFig(c)).map(t=>({t,n:0,star:false})),it=J;" + row + "})()"
    got = said(piece, [{"cells": c} for c in (["ITC", "SBIN", "RELIANCE"], ["ITC", "SBIN", "Nobody"], ["RELIANCE", "Reliance Industries", "5"], ["RELIANCE", "Nobody"])], before=know)
    assert got == [["ITC", "SBIN", "RELIANCE"], ["ITC", "SBIN", "Nobody"], ["RELIANCE"], ["RELIANCE", "Nobody"]]


def test_what_a_browser_kept_in_another_form_does_not_stop_a_page():
    theme = (PAGES.parent / "theme.js").read_text(encoding="utf-8")
    kept = theme[theme.index("const keptList="):theme.index("let mine=new Set(")]
    asked = [["mine", '["TCS",null,5]'], ["mine", "{}"], ["mine", "[1"], ["watch", '[null,{"c":"TCS"},{"d":1},5]'], ["watch", None]]
    got = said("const out=keptList(K)", [{"K": k, "V": v} for k, v in asked], before="const store={get:()=>V};" + kept)
    assert got == [["TCS"], None, None, [{"c": "TCS"}], None]
    for name in ("theme.js", "pages/stock/page.js"):
        assert "JSON.parse(store.get('mine')" not in (PAGES.parent / name).read_text(encoding="utf-8") and "JSON.parse(store.get('watch')" not in (PAGES.parent / name).read_text(encoding="utf-8")
    assert "typeof w.q!=='string'||!w.on" in (PAGES / "screener" / "page.js").read_text(encoding="utf-8")
