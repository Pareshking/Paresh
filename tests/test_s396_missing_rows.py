"""S396: the approved parts that were lost on the way to the new pages (docs/archive/S388_BUILD/step_17_row_check.md) and stand there again. The
shares, prices and flows are made up here; whether a part is drawn is looked at in a browser by scripts/newlook_check.mjs."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "static" / "newlook" / "pages"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not here")


def script(page: str) -> str:
    return (PAGES / page / "page.js").read_text(encoding="utf-8")


def part(js: str, start: str, end: str) -> str:
    """The lines of a page's script from the one that begins with `start` to the one before `end`."""
    i = js.index("\n" + start) + 1
    return js[i:js.index("\n" + end, i)]


def run(code: str):
    return json.loads(subprocess.run([NODE, "-e", code], capture_output=True, text=True, check=True).stdout)


# ── Screener: "What if the months counted otherwise?" opened empty ─────────────

@needs_node
def test_the_fold_of_the_months_is_never_empty():
    """Before the five periods are here it shows the site's own order whole; a weight touched meanwhile says that they are being read, then what they
    say; when they do not come it says so, and asks again at the next touch."""
    js = script("screener")
    own = part(js, "const P5=[1,3", "/* ---------- keeping a wish")
    code = ("const PUT={},put=(k,h)=>{PUT[k]=h},M={weights:[10,30,30,20,10],equal:{tm:3}},RULE={buy:2},MI='-',ST=null,pl=(n,a,b)=>n===1?a:b,num=String,orList=a=>a.join(' and '),S={w:null,f:{}},"
            "ROWS={},DATA={lists:{tm:[['A'],['B'],['C']]}},L={k:'tm',rows:['A','B','C'].map((s,i)=>({s,n:s,site:i+1}))},store={set(){}},foldMoved=()=>{},steady=(q,f)=>f(),refocus=()=>{};"
            "let wake,asked=0,answer;const $=q=>q==='#f-order'?{addEventListener:(t,f)=>{wake=f}}:{},document={getElementById:()=>1,activeElement:null},FIGURES={_take:()=>{asked++;return new Promise(r=>{answer=r})}};"
            + own + ";(async()=>{const out=[],see=()=>out.push([PUT.order1.match(/own2\">(.*?)<\\/p>/)[1],/data-do=\"use\" disabled/.test(PUT.order1),asked]);"
            "own();see();wake({target:{open:true}});own();see();TRY=[100,0,0,0,0];months();own();see();"                 # opened, then touched before they are here
            "answer();await 0;await 0;await 0;see();"                                                                   # they did not come
            "months();own();ROWS['~months']={tm:[[1,2,3],[3,2,1],[3,2,1],[3,2,1],[3,2,1]]};answer();await 0;await 0;await 0;see();"     # the second time they did
            "console.log(JSON.stringify(out))})()")
    got = run(code)
    assert got[0][0] == got[1][0] == "This is the order every page uses." and got[0][1] and got[1][2] == 1
    assert got[2] == ["The five periods of every share are being read.", True, 1]                  # asked once, not twice
    assert got[3] == ["The five periods could not be read just now. Try it once more in a minute.", True, 1]
    assert got[4] == ["<b>1 of the strongest 2 would be others:</b> C instead of the open dots.", False, 2]


def test_the_check_in_the_browser_opens_every_fold():
    js = (ROOT / "scripts" / "newlook_check.mjs").read_text(encoding="utf-8")
    assert "opens empty" in js and js.index("await folds(p)") < js.index("--folds') await done()") < js.index("for (const width of [320, 390, 768, 1280])")
