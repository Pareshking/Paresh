"""The shared parts of the new pages (theme.js, theme.css), mended after both testers' rounds of 2 January 2027: the bar that comes back, tables of figures that
stay open, wide tables that say so, the tab at the foot of the page. What needs a browser was pressed by hand; the finds are listed in the pull request."""
from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest

from src.newlook import pages

THEME = (pages.STATIC / "theme.js").read_text(encoding="utf-8")
CSS = (pages.STATIC / "theme.css").read_text(encoding="utf-8")
NODE = shutil.which("node")


def _node(code: str):
    if NODE is None:
        pytest.skip("node is not installed")
    done = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-900:]
    return json.loads(done.stdout)


_BAR = """
const window={},hears={},on=new Set,hdr={offsetHeight:99,classList:{toggle:(k,v)=>v?on.add(k):on.delete(k),remove:k=>on.delete(k)},addEventListener(){}},menu={open:false,matches(){return this.open}};
const $=s=>s==='#menu'?menu:hdr,$$=()=>[],QUEUE={do:(h,f)=>f()},document={documentElement:{style:{setProperty(){}}}};globalThis.ResizeObserver=class{observe(){}};
let scrollY=0,quiet=0,clock=10000;const performance={now:()=>clock};const addEventListener=(t,f)=>(hears[t]??=[]).push(f);
"""


def _bar(steps: str) -> list[str]:
    piece = re.search(r"^function slimBar\(\)\{.*?^\}\n", THEME, re.S | re.M)[0]
    return _node(_BAR + piece + "slimBar();const out=[],to=(...a)=>{for(const y of a){clock+=16;scrollY=y;hears.scroll.forEach(f=>f())}out.push([...on].join())};" + steps + "console.log(JSON.stringify(out))")


def test_the_bar_leaves_on_the_way_down_and_comes_back_on_a_small_way_up():
    """From the middle of a page the menu was about 12 screens away on a phone: only the choice of a list came back, and a page without one brought nothing."""
    assert _bar("to(40);to(120,300,600);to(597);to(590);to(594);to(600);to(300,90,40);to(0);") == ["", "away", "away", "full", "full", "away", "full", ""]


def test_a_jump_to_a_part_brings_no_bar_over_its_heading():
    """Tap on a tab, and the page goes up: that is not the reader's own way up. His hand on the page ends it."""
    tap = "hears.click.forEach(f=>f({target:{closest:()=>1}}));"
    assert _bar(f"to(3000);{tap}to(2500,2000,1500);clock+=400;to(1490);") == ["away", "away", "full"]
    assert _bar(f"to(3000);{tap}hears.touchmove.forEach(f=>f());to(2900);") == ["away", "full"]


def test_an_open_menu_keeps_the_bar():
    assert _bar("to(3000);to(2900);menu.open=true;to(3100,3300);menu.open=false;to(3400);") == ["away", "full", "full", "away"]
    assert ".bar.full,.bar:has(:is(.site,.pick,.asof) :focus-visible,.menu:popover-open){position:sticky;inset-block-start:0!important}" in CSS
    assert "@media (prefers-reduced-motion:no-preference){.bar:is(.full,.away){transition:inset-block-start" in CSS and ".bar{transition" not in CSS


def test_what_sticks_under_the_bar_knows_its_whole_height():
    for page, words in {"screener": "~main{--top:calc(var(--barh,0px) - 1px)!important}", "actions": "body:has(.bar.full) .held{inset-block-start:var(--barh,0px)}"}.items():
        assert words in (pages.STATIC / f"pages/{page}/page.css").read_text(encoding="utf-8"), page


def test_an_open_table_of_figures_stays_open_when_its_picture_is_drawn_anew():
    """Every switch shut it: 9 tables on Backtest, 190 to 318 px vanished each and the control left the finger (T3, P6)."""
    under = re.search(r"^const OPENFIGS=.*?^\}\n", THEME, re.S | re.M)[0]
    dom = ("const made=[];class E{constructor(t,c,x){this.t=t;this.a={};this.k=[];this.h={};this.textContent=x}append(...k){this.k.push(...k)}setAttribute(k,v){this.a[k]=String(v)}addEventListener(t,f){this.h[t]=f}}"
           "const el=(t,c,x)=>new E(t,c,x),folded=(t,l)=>{const e=new E('div');e.fill=()=>{e.filled=t.rows};return e},howto=t=>t,capt=howto,turns=()=>{};let uid=0;")
    out = _node(dom + under + "const host={id:'c-life',append(u){this.u=u}},draw=n=>{under(host,{label:'A',table:{rows:n}});const[b,t]=host.u.k;return[b,t]},see=([b,t])=>[t.hidden,b.a['aria-expanded'],t.filled??null];"
                      "const a=draw(1),out=[see(a)];a[0].h.click();out.push(see(a));const b=draw(2);out.push(see(b));b[0].h.click();out.push(see(b),see(draw(3)));console.log(JSON.stringify(out))")
    assert out == [[True, "false", None], [False, "true", 1], [False, "true", 2], [True, "false", 2], [True, "false", None]]
    for p in pages.STATIC.glob("pages/*/page.js"):
        assert "openTable" not in p.read_text(encoding="utf-8"), p.parent.name                     # one way for all pages


def test_the_foot_of_the_page_belongs_to_the_last_part():
    """Jumped to the end of Market, the tabs went on naming "Today" (F2)."""
    tabs = THEME[THEME.index("function tabs("):]
    assert "spots.push([end,'.foot'])" in tabs and "(atEnd()?end:e.target.dataset.stop)" in tabs and "else if(atEnd())mark('#'+end)" in tabs


def test_every_table_wider_than_its_box_says_so():
    """Indices said it, Market did not, over the same kind of table (F3)."""
    assert "queueMicrotask(()=>wr.parentNode&&sideways([wr]))" in THEME and "sideways($$('main .scroll').filter(" in THEME and "if(t._told)return;t._told=1" in THEME


def test_what_can_be_pressed_does_not_look_like_the_key_to_a_colour():
    """The thick orange line under "the portfolio" is a key and does nothing; the same line on Backtest opened a setting."""
    press = re.search(r"^\.press\{.*$", CSS, re.M)[0]
    assert "underline dotted var(--ink2)" in press and "--yours" not in press
