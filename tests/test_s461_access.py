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
