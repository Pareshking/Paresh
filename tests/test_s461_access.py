"""The new pages for who uses no mouse or cannot see (S461): each test holds one find of the audit of 2 January 2027, pressed and read in a browser first,
with keys alone and with what the browser tells a screen reader."""
from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest

from src.newlook import pages

PAGES = sorted(p.name for p in (pages.STATIC / "pages").iterdir() if (p / "page.html").exists())
NODE = shutil.which("node")


def _page(name: str, kind: str = "html") -> str:
    return (pages.STATIC / f"pages/{name}/page.{kind}").read_text(encoding="utf-8")


def _node(code: str):
    if NODE is None:
        pytest.skip("node is not installed")
    done = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-900:]
    return json.loads(done.stdout)


def _first(name: str) -> str:
    """The id of the first section of a page; two pages are written by their script, and the first tab's part is theirs."""
    main = _page(name).split("<main", 1)[1]
    return re.search(r'<section id="(\w+)"', main)[1] if "<section" in main else re.search(r'<section id="(\w+)" class="zone z1 tab-a"', _page(name, "js"))[1]


@pytest.mark.parametrize("name", PAGES)
def test_skip_to_the_first_part_leads_to_the_first_part(name):
    """On Market and Portfolio it led one to two screens further down: past the headline, the answer and the first figures, and nobody said so."""
    to, words = re.search(r'<a class="skip" href="#(\w+)">([^<]+)</a>', _page(name)).groups()
    if words == "Skip to the first part":
        assert to == _first(name)
    else:       # another part, named
        assert words in ("Skip to today's answer", "Skip to the table", "Skip to the long line")


@pytest.mark.parametrize("name", PAGES)
def test_who_comes_by_a_link_begins_at_the_part_with_the_heading(name):
    """The frame gives the keys to the first section that can take them (frame.js, arrive). On Backtest that was the long line: the heading of the page and its
    table of results lay above it, and who cannot see was not told of them."""
    text = _page(name).split("<main", 1)[1]
    first = re.search(r'<section[^>]* tabindex="-1"[^>]*>', text if "<section" in text else _page(name, "js")[_page(name, "js").index('class="zone z1 tab-a" tabindex="-1"') - 30:])[0]
    assert 'aria-labelledby="h1"' in first or name == "portfolio" and 'id="result"' in first


_CHIPS = """
const S={f:{}},nk=String,usual=()=>'',left=()=>({n:50}),onReady=()=>false,readyLeft=()=>20,tm1=()=>false,wished=()=>false,KS=['ix'],has=()=>true,K={ix:{c:()=>'Nifty 50'}},
L={N:1000,rows:Array(7).fill(0)},fits=()=>true,mine=new Set;
"""


def test_a_choice_and_its_count_are_two_things_for_the_ear():
    """The count stands a little to the right of the words, by a margin alone: a screen reader ran them together, and "Nifty 50" with its 50 shares was heard as
    "Nifty 5050", "over 100" with 44 as "over 10044"."""
    js = _page("screener", "js")
    code = "".join(re.search(rf"^{re.escape(start)}.*?\n(?={end})", js, re.S | re.M)[0] for start, end in (("const BESIDE=", ""), ("const chipB=", ""), ("const readyB=", ""), ("function nothing(){", r"/\*")))
    got = _node(_CHIPS + code + """
const ear=h=>h.replace(/<[^>]*>/g,'').trim();
console.log(JSON.stringify([ear(chipB({k:'ix',v:'n50',l:'Nifty 50'})),ear(readyB({l:'Strongest 20'},0)),[...nothing().matchAll(/<button.*?<[/]button>/g)].map(b=>ear(b[0]))]))""")
    assert got == ["Nifty 50: 50", "Strongest 20: 20", ["without \u201cNifty 50\u201d: 7", "Clear all: 1000"]]
    assert '<span class="vh">: </span>' in js and re.search(r"^\.vh\{position:absolute", (pages.STATIC / "theme.css").read_text(encoding="utf-8"), re.M)      # seen by nobody, and it takes no room


FRAME = (pages.STATIC / "frame.js").read_text(encoding="utf-8")


def _frame(*starts: str) -> str:
    """Whole functions of the frame by how they begin: one line, or to the brace at the margin."""
    return "\n".join(re.search(rf"^{re.escape(s)}(?:.*\n(?:  .*\n)+\}}|.*)", FRAME, re.M)[0] for s in starts)


_PAGE = """
let scrollY=900,ring=true;const body={matches:()=>false},link=(t,i)=>({tagName:'A',id:'',dataset:{},textContent:t,i,matches:q=>q===':focus-visible'?ring:true,focus(o){document.activeElement=this;this.how=o}}),
page=()=>[link('Divi’s Laboratories',0),link('Figures',1),link('Figures',2)];
let es=page();const document={body,activeElement:body},S={key:'dashboard|',came:'',search:'',root:{contains:e=>es.includes(e)}},location={hash:'',href:'',search:''},CSS={escape:x=>x},
history={state:null,replaceState(s){this.state=JSON.parse(JSON.stringify(s))}},$$=()=>es,$=()=>({focus(){document.activeElement='first part'}}),alone=()=>{},chosen=()=>null,named=()=>'',seen=()=>[];
"""


def test_back_gives_the_keys_back_to_the_link_they_left_by():
    """Back brought the height back and not the keys: they lay on nothing, and the next Tab threw the page from the seventh share to "Skip to today's answer" at
    the top. Who used a mouse, or came by a link, sees no change."""
    code = _PAGE + _frame("const signs =", "const KEYS =", "const keysOn =", "function arrive()", "const mark =") + """
const out=[],leave=i=>{document.activeElement=i==null?body:es[i];mark();es=page();document.activeElement=body};
leave(2);arrive();out.push([document.activeElement.i,document.activeElement.how]);
leave(0);arrive();out.push(document.activeElement.i);
ring=false;leave(2);arrive();out.push(document.activeElement===body);                       // left by a tap
ring=true;leave(2);es=es.slice(0,1);arrive();out.push(document.activeElement===body);       // the line is gone
leave(1);document.activeElement=es[0];arrive();out.push(document.activeElement.i);           // the reader was quicker
leave(1);history.state=null;S.came=S.key;arrive();out.push(document.activeElement);          // a link, not Back
leave(1);leave(null);arrive();out.push(document.activeElement===body);                       // nothing is kept from before
console.log(JSON.stringify(out))"""
    assert _node(code) == [[2, {"preventScroll": True}], 0, True, True, 0, "first part", True]


def test_the_day_of_the_prices_takes_the_keys_along_on_the_screener():
    """Wide, the folds at the foot stand open under a heading and their own line is not drawn. "Prices to the close of ..." set the focus on that line: nothing
    happened, the page stood at the foot and the keys still in the header."""
    land = re.search(r"^const land=id=>\{.*?focus\(\{preventScroll:true\}\);", _page("screener", "js"), re.S | re.M)[0] + "};"
    code = """
let at='the header';const el=(n,o)=>({n,tabIndex:-1,drawn:true,getClientRects(){return this.drawn?[1]:[]},focus(){if(this.drawn&&(this.can||this.set))at=this.n},scrollIntoView(){},...o,
get tabIndex(){return this.can?0:-1},set tabIndex(v){this.set=v}}),sum=el('its line',{can:true}),head=el('its heading'),fold=Object.assign(el('fold'),{tagName:'DETAILS'}),table=Object.assign(el('table'),{tagName:'SECTION'}),
document={getElementById:i=>i==='ages'?fold:table},$=(s,d)=>d===fold?(s==='summary'?sum:s==='.deskhead'?head:null):null;
""" + land + "const out=[];land('ages');out.push(at,sum.set??null);sum.drawn=false;land('ages');out.push(at,head.set);land('rows');out.push(at);console.log(JSON.stringify(out))"
    assert _node(code) == ["its line", None, "its heading", -1, "table"]


@pytest.mark.parametrize("name", PAGES)
def test_a_page_script_can_be_read(name, tmp_path):
    """A name given twice stops the whole page ("could not be loaded"), and a test of a cut piece does not see it. Put together as the frame does (frame.js, parts)."""
    if NODE is None:
        pytest.skip("node is not installed")
    (tmp_path / "one.mjs").write_text("export default()=>{" + (pages.STATIC / "theme.js").read_text(encoding="utf-8") + "\nQUEUE.guard(()=>{\n" + _page(name, "js") + "\n})}", encoding="utf-8")
    done = subprocess.run([NODE, "--check", str(tmp_path / "one.mjs")], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[:900]


def test_no_figure_of_sectors_is_cut_when_the_letters_are_twice_as_large():
    """On a phone with letters at 200% the list was cut at the edge of the screen and could not be pushed sideways: a lead of +19 points read "+1"."""
    css = _page("sectors", "css")
    large = css.split("@media (max-width:19.9em){", 1)[1]       # no phone with letters of the usual size is as narrow as that
    assert large.startswith("#list{overflow-x:visible}") and css.index("#list{overflow-x:clip}") < css.index("@media (max-width:19.9em){")
    assert "grid-template-columns:minmax(0,7.4rem)" in large and ".se .nm small em{white-space:normal}" in large      # the name gives way, not the figure


@pytest.mark.parametrize("name,below,what", [("indices", "16.9em", ".sh,.six .it>summary"), ("portfolio", "16em", ".mg,.pic .str,.shown .str"), ("screener", "19.9em", ".tb"), ("screener", "19.9em", ".mvt,.fold :is(.lt,.tw)")])
def test_figures_side_by_side_do_not_lie_on_each_other_when_the_letters_are_twice_as_large(name, below, what):
    """On a phone with letters at 200% the columns became narrower than their figures: the six sizes of the market on Indices could not be read at all, and in the
    table of months on Portfolio the minus of a month lay under the month before it. They keep their room, and the page is pushed sideways.
    Measured on a phone of 390 px: at 125% nothing touches on Indices and Portfolio, and there the page must stay as wide as the phone; figures begin to touch at 150% and 175%."""
    large = _page(name, "css").split("@media (max-width:" + below + "){", 1)[1].split("\n")[0]
    assert re.search(re.escape(what) + r"\{min-inline-size:[\d.]+rem\}", large)
