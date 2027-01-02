"""The new pages for who reads with large letters or by ear (S464): what the audit of 2 January 2027 found hard. Each was measured in a browser first, on a phone
390 px wide with the browser's letters at 125, 150, 175 and 200%.

An em in a media query is the browser's own letter: a phone of 390 px is 24.4em wide at the usual size, 19.5em at 125% and 12.2em at 200%. The narrowest phone in
use (320 px) is 20em, so that a rule below 19.9em touches nobody whose letters have the usual size."""
from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest

from src.newlook import pages

PAGES = sorted(p.name for p in (pages.STATIC / "pages").iterdir() if (p / "page.html").exists())
NODE = shutil.which("node")
THEME = (pages.STATIC / "theme.css").read_text(encoding="utf-8")
FRAME = (pages.STATIC / "frame.js").read_text(encoding="utf-8")


def _page(name: str, kind: str = "html") -> str:
    return (pages.STATIC / f"pages/{name}/page.{kind}").read_text(encoding="utf-8")


def _node(code: str):
    if NODE is None:
        pytest.skip("node is not installed")
    done = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-900:]
    return json.loads(done.stdout)


def _below(css: str, em: float) -> str:
    """Every rule that holds on a screen narrower than this many letters, and only there."""
    out = []
    for m in re.finditer(r"@media \(max-width:([\d.]+)em\)\{", css):
        depth, i = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        if em <= float(m[1]) <= 19.9:
            out.append(css[m.end():i - 1])
    return "\n".join(out)


# ---------- 1. the header and the names at the foot ----------
def test_close_of_stands_over_its_day_and_not_on_the_name_of_the_page():
    """At 175% it lay on the name on five pages, at 200% on eleven, by 15 to 115 px: "Dashboard" and "Close of 1 Jan" could not be read."""
    assert ".asof .slim{display:block}" in _below(THEME, 12.2)
    assert ".asof .slim" not in re.sub(r"@media \(max-width:16em\)\{[^\n]*", "", THEME.split("(S464)")[1])      # at 125% both fit in one line


def test_on_a_phone_of_360_px_the_day_is_a_little_smaller():
    """With letters at 200% "Dashboard" and the day still met there by 17 px, and a reading such as "-0.57 lakh Cr Indian institutions" ended outside the screen."""
    assert ".asof a{font-size:.8em}.rd span{flex-wrap:wrap}" in _below(THEME, 360 / 32) and ".asof a{font-size" not in _below(THEME, 390 / 32)


def test_the_names_at_the_foot_stand_in_two_rows_with_large_letters():
    """Five names in one row ran into each other from 175% on. In two rows each keeps the height a finger needs."""
    assert ".stops{flex-wrap:wrap}.stops a{min-block-size:48px}" in _below(THEME, 19.5)


# ---------- 2. a wide table is pushed by itself ----------
def test_a_table_too_wide_is_pushed_in_its_own_box_and_not_the_page():
    """At 150% six pages were pushed sideways by a table, at 200% nine, by 23 to 346 px: the words above and below it then ended outside the screen. A box that holds a
    table alone is pushed; a table among words stands in a box of its own, which does not exist at the usual size."""
    large = _below(THEME, 19.5)
    assert re.search(r"^\.push\{display:contents\}$", THEME, re.M)
    assert ".push{display:block" in large
    box = re.search(r":is\(\.push,main :has\(>table:only-child\)\):not\(\.scroll\)\{([^}]*)\}", large)[1]
    assert {"overflow-x:auto", "contain:inline-size", "position:relative"} <= set(box.split(";"))      # pushed; gives its width to no grid; keeps the words for the ear inside


# tables that need no box: these hold on a screen of 12 letters by a rule of their own
FITS = {"market": r'class="tbl num mini',       # letters drawn together below 19em
        "backtest": r'class="otab num"',        # a grid of two to four figures below its name
        "data": r'aria-label="\$\{name\}"'}     # put into boxes that are pushed at every width (.scroll)


@pytest.mark.parametrize("name", PAGES)
def test_every_table_stands_in_a_box_that_can_be_pushed(name):
    """A new table among words must get its box, or the whole page is pushed again."""
    bare = []
    for kind in ("html", "js"):
        text = _page(name, kind)
        for m in re.finditer(r"<table\b[^>]*>", text):
            end = text.find("</table>", m.end()) + len("</table>")
            before, after = text[:m.start()], text[end:]
            alone = re.search(r"<div\b[^<]*>\s*$", before) and after.lstrip().startswith("</div>") or re.search(r"innerHTML=`$|rows6=drawn_\?'':`$", before) and after[0] == "`"
            months = name == "portfolio" and 'class="mg"' in m[0] and "host.innerHTML='<div class=\"push\">'+" in before[-900:]
            if not (alone or months or 'class="ages"' in m[0] or name in FITS and re.search(FITS[name], m[0])):
                bare.append(f"{kind} {text.count(chr(10), 0, m.start()) + 1}: {m[0]}")
    assert not bare


def test_the_place_of_a_share_is_seen_before_the_table_is_pushed():
    """Screener at 200%: a box that kept the margin of the page ended just before the column with the place, the one figure the page is about."""
    large = _below(_page("screener", "css"), 18)
    assert "#tbin{margin-inline-end:calc(-1*var(--gut))}" in large and "#tbin{margin-inline-end" not in _below(_page("screener", "css"), 19)


def test_how_old_each_figure_is_stands_under_its_name():
    """The list at the foot of every page: name and day side by side were wider than the phone at 200%."""
    assert ".ages,.ages :is(tbody,tr,th,td){display:block}" in _below(THEME, 12.2)


def test_the_grey_places_while_a_page_loads_still_know_the_tables():
    """A box that is not drawn itself counts as unseen in the browser (checkVisibility); what it holds is seen. Without this every table in such a box was missing
    from the grey places of the next visit."""
    shape = re.search(r"^function shape\(\) \{\n(?:  .*\n)+\}", FRAME, re.M)[0]
    code = """
const innerHeight=800,scrollY=0,width=()=>390;
const el=(tag,display,box,kids=[])=>({nodeType:1,tagName:tag,display,childNodes:kids,children:kids,matches:()=>false,closest:()=>null,
 checkVisibility(){return !/none|contents/.test(this.display)},getBoundingClientRect:()=>({left:box[0],top:box[1],width:box[2],height:box[3],right:box[0]+box[2],bottom:box[1]+box[3]})});
const getComputedStyle=e=>({display:e.display,borderTopWidth:'0',borderLeftWidth:'0',backgroundColor:'rgba(0, 0, 0, 0)'});
const pic=(y,d='inline')=>el('svg',d,[20,y,300,100]),none=[0,0,0,0];
const main={children:[el('DIV','block',[0,0,390,600],[el('DIV','contents',none,[pic(50)]),el('DIV','none',none,[pic(200,'none')]),pic(350)])]};
const $=s=>s==='main'?main:null,document={createRange:()=>({})};
""" + shape + "\nconsole.log(JSON.stringify(shape().r))"
    assert _node(code) == [[20, 50, 300, 100, 1], [20, 350, 300, 100, 1]]


def test_the_sheet_of_one_s_own_test_keeps_its_button_in_sight():
    """At 150% and more the button Apply ended outside the screen, and the last settings lay under the foot of the sheet, where no push brought them out."""
    large = _below(_page("backtest", "css"), 16.25)
    assert '"b g" auto/minmax(0,1fr) 5.6rem' in large and ".own .oset{padding-block-end:3rem}" in large


def test_the_sheet_of_filters_is_as_wide_as_the_phone():
    """Screener on a phone at 150% and more: the button at the foot was wider than the phone and took the whole sheet along. Choices, their counts and "Clear all"
    ended up to 247 px outside the screen, and the sheet cuts what does not fit."""
    large = _below(_page("screener", "css"), 19.5)
    assert ".sheet[open]{grid-template-columns:minmax(0,1fr)}.sheet .ch{white-space:normal;text-align:start}" in large and ".shfoot .btn{min-inline-size:min(12rem,100%)}" in large


def test_the_room_to_the_selling_limit_keeps_its_words_on_the_screen():
    """The bar grows with the letters and its words had 101 px beside it: the page of every share in the portfolio was 429 px wide on a phone of 390."""
    css = _below(_page("stock", "css"), 12.2)
    assert ".near1:not(.past){flex-wrap:wrap}" in css and ".near1:not(.past) span{flex:1 1 100%}" in css


def test_the_bar_of_a_share_leaves_the_screen_whole():
    """Three links under each other made it 393 px high; 105 px of it stayed on the screen all the way down."""
    assert ".bar.away{inset-block-start:-16rem}" in _below(THEME, 12.2)
    assert ".acts :is(.act,.on-link){min-block-size:48px}" in _below(_page("stock", "css"), 12.2)


@pytest.mark.parametrize("name,rule", [
    ("dashboard", ".fourfig{grid-template-columns:auto}"), ("actions", ".plan div{grid-template-columns:minmax(0,1fr)}"), ("screener", ".tw{columns:1}"),
    ("portfolio", ".beneath{grid-template-columns:minmax(0,1fr)}"), ("indices", ".yt{min-inline-size:19rem}"), ("sectors", ".rd strong{white-space:normal;flex:initial}"),
    ("backtest", ".exten em,.exten>.exb{grid-column:1/-1}"), ("data", ".ten{display:grid;grid-template-columns:repeat(5,minmax(0,1fr))}"),
    ("guide", ".three3{grid-template-columns:minmax(0,1fr)}"), ("stock", ".when div{flex-wrap:wrap;gap:0 1rem}"), ("screener", ".pmb,.pmb button{inline-size:100%}"),
    ("actions", ".kick>b{white-space:normal}")])
def test_what_is_no_table_gives_way_by_itself(name, rule):
    """Figures side by side, lists in columns and squares were as wide as the tables: they stand below each other or break."""
    assert rule in _below(_page(name, "css"), 12.2)


# ---------- 4. the Dashboard on a wide screen with large letters ----------
def test_the_marks_of_the_scale_of_two_pictures_stand_on_the_screen():
    """On a screen of 1440 px with letters at 200% the page has the phone's layout and the wide pictures: "-10%" to "-60%" stood 46 to 48 px left of the screen.
    The two pictures share one scale, so they get one margin. At the usual size the rule never holds: 47.99 letters are 768 px."""
    css = _page("dashboard", "css")
    wide, letters, rule = re.search(r"@media \(min-width:(\d+)px\) and \(max-width:([\d.]+)em\)\{(#c-dots.*)\}\n", css).groups()
    assert float(letters) * 16 < int(wide)
    dots, fall = re.search(r"#c-dots\{margin-inline:calc\(([\d.]+)rem - var\(--gut\)\) 0\}#c-fall\{padding-inline:([\d.]+)rem var\(--gut\)\}", rule).groups()
    assert dots == fall and float(dots) * int(wide) / float(letters) >= 48      # the widest mark, and the 14 px between it and the picture


def test_the_answer_beside_the_dots_lies_on_no_words_when_the_letters_are_larger():
    """"Is a share this far down a bargain?" stands in the empty corner of the picture. At 150 and 175% it was higher than the corner and covered how to read the
    picture; it then stands below it, as on a smaller screen."""
    on = re.search(r"const b=\$\('#bargain'\),box=svg\.parentNode,on=([^;]*?)/\*", _page("dashboard", "js"))[1]
    got = _node("const out=[];for(const em of [90,72,60,51]){const g={S:{wide:true}},matchMedia=q=>({matches:em<=+q.match(/max-width:([\\d.]+)em/)[1]});out.push(" + on + ")}console.log(JSON.stringify(out))")
    assert got == [True, True, False, False]       # 1440 px with letters at 100, 125, 150 and 175%


# ---------- 6. an answer that changes is said ----------
def _line(name: str, start: str) -> str:
    return re.search(rf"^ *{re.escape(start)}.*$", _page(name, "js"), re.M)[0].strip()


def test_what_other_weights_change_is_said_once():
    """Screener, "What if the months counted otherwise?": a ready set or a step changed the twenty names below it, and who listens heard only the button."""
    got = _node("""const say={},own={textContent:'2 of the strongest 20 would be others: A and B instead of the open dots.'},$=s=>s==='#say'?say:s==='#f-order .own2'?own:null;
""" + _line("screener", "const sayOrder=") + "sayOrder();console.log(JSON.stringify(say.textContent))")
    assert got == "2 of the strongest 20 would be others: A and B."      # the dots are for the eye
    for press in ("else if(d.pre)", "else if(d.step)"):
        assert _line("screener", press).count("sayOrder()") == 1
    assert "`);sayOrder()}}};w?w.then(end):end()};" in _line("screener", "const months=")     # the five periods came later: their answer is said then


def test_what_was_held_on_a_date_is_said_when_the_date_changes():
    """Backtest, "What did it hold on my date?": month and year changed the list without a word. A day marked in the picture above sets them too; that is said there."""
    js = _page("backtest", "js")
    code = re.search(r"ly\.onchange=lm\.onchange=\(\)=>\{.*?\};show\(\);", js)[0]
    got = _node("""let own=false,n=19;const ly={},lm={},say={textContent:''},head={},$=s=>s==='#say'?say:head,show=()=>{head.textContent=`${++n} shares, with their part of the money`};const out=[];
""" + code + "out.push(say.textContent);lm.onchange();out.push(say.textContent);ly.onchange();out.push(say.textContent);console.log(JSON.stringify(out))")
    assert got == ["", "21 shares, with their part of the money", "22 shares, with their part of the money"]


def test_how_many_changes_fit_a_word_is_said_once_the_typing_rests():
    """Backtest, "Find a change": the list grew shorter at every letter, in silence."""
    code = re.search(r"let rest=0;\$\('#find2'\)\.addEventListener\('input',.*?\},500\)\}\)", _page("backtest", "js"))[0]
    got = _node("""let on;const say={set textContent(t){said.push(t)}},said=[],$=s=>s==='#say'?say:{addEventListener:(_,f)=>on=f},tab=q=>['stop loss','stop 10%','sector'].filter(x=>x.includes(q)).length,
waits=[];globalThis.setTimeout=(f,ms)=>waits.push([f,ms]);globalThis.clearTimeout=i=>{if(i)waits[i-1]=null};const type=w=>{for(let i=1;i<=w.length||i===1;i++)on({target:{value:w.slice(0,i)}});waits.splice(0).forEach(w=>w&&w[0]())};
""" + code + ";type('stop');type('zzz');type('');console.log(JSON.stringify(said))")
    assert got == ["2 found", "No change by that word", "All 3 changes"]


# ---------- 7. the keys are not lost with the button they pressed ----------
def test_clear_the_mark_gives_the_keys_to_the_line():
    """Backtest: the button goes as it is pressed, and the keys stood on nothing."""
    got = _node("""let HELD='2008-01-08',on,keys='button';const hold=d=>{HELD=d;keys='nothing'},$=s=>s==='#holdrow'?{addEventListener:(_,f)=>on=f}:s==='#c-line .scrub'?{focus(){keys='the line'}}:null;
""" + _line("backtest", "$('#holdrow').addEventListener('click'") + """
const press=b=>{keys='button';on({target:{closest:()=>b}});return[HELD,keys]};console.log(JSON.stringify([press({id:'letgo',dataset:{}}),press({id:'',dataset:{d:'2009-03-09'}})]))""")
    assert got == [[None, "the line"], ["2009-03-09", "nothing"]]      # another day's button stays, and so do its keys (hold moves nothing)


def test_after_the_last_choice_is_taken_away_the_keys_stand_on_the_list():
    """Screener: the chip goes with its choice. While others are left the keys go to the first of them, as before."""
    code = re.sub(r"^else ", "", _line("screener", "else if(d.drop)"))
    got = _node("""const body='nothing',document={activeElement:body,body},S={f:{ix:['n50'],size:['big']}},go=()=>{document.activeElement=body},
refocus=()=>{if(Object.keys(S.f).length)document.activeElement='a chip'},$=s=>({focus(){document.activeElement=s}});const out=[];
for(const k of ['ix','size']){const d={drop:k};""" + code + "out.push(document.activeElement)}console.log(JSON.stringify(out))")
    assert got == ["a chip", "#list"]
    assert re.search(r'<section id="list"[^>]* tabindex="-1"', _page("screener"))
